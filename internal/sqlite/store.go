package sqlite

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"net/url"
	"path/filepath"

	"github.com/daidaiiro-519/agentic-scrum/internal/backlog"
	_ "modernc.org/sqlite"
)

type Store struct{ db *sql.DB }

func Open(path string) (*Store, error) {
	return open(path, false, false)
}

// A reader in another sandbox may not be able to create WAL sidecar files.
func OpenJournal(path string, readOnly bool) (*Store, error) {
	return open(path, true, readOnly)
}

func open(path string, journal, readOnly bool) (*Store, error) {
	abs, err := filepath.Abs(path)
	if err != nil {
		return nil, err
	}
	path = filepath.ToSlash(abs)
	if path[0] != '/' {
		path = "/" + path
	}
	u := url.URL{Scheme: "file", Path: path}
	dsn := u.String() + "?_pragma=busy_timeout(5000)&_txlock=immediate"
	if readOnly {
		dsn += "&mode=ro"
	}
	db, err := sql.Open("sqlite", dsn)
	if err != nil {
		return nil, err
	}
	db.SetMaxOpenConns(1)
	if readOnly {
		return &Store{db}, nil
	}
	if journal {
		_, err = db.Exec(`PRAGMA journal_mode=DELETE;
 CREATE TABLE IF NOT EXISTS jamlow_journal (
 revision INTEGER PRIMARY KEY,kind TEXT NOT NULL,focus TEXT NOT NULL,note TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')));
 CREATE TABLE IF NOT EXISTS jamlow_selection (slot INTEGER PRIMARY KEY, item TEXT NOT NULL);`)
	} else {
		_, err = db.Exec(`PRAGMA journal_mode=WAL;`)
	}
	if err == nil {
		_, err = db.Exec(`
 CREATE TABLE IF NOT EXISTS relay_events (
 seq INTEGER PRIMARY KEY, stream TEXT NOT NULL, version INTEGER NOT NULL,
 kind TEXT NOT NULL, payload TEXT NOT NULL,
 created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 UNIQUE(stream,version));`)
	}
	if err != nil {
		db.Close()
		return nil, err
	}
	return &Store{db}, nil
}
func (s *Store) Close() error { return s.db.Close() }

var ErrConflict = errors.New("別の判断が記録されています。一覧を更新してください")

// BEGIN IMMEDIATE serializes the version check and append across local processes.
func (s *Store) Append(ctx context.Context, e backlog.Event) error {
	if e.Version < 1 {
		return ErrConflict
	}
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	defer tx.Rollback()
	data, err := json.Marshal(e.Proposal)
	if err != nil {
		return err
	}
	rows, err := tx.QueryContext(ctx, "SELECT stream,version,kind,payload FROM relay_events WHERE stream=? ORDER BY version", e.ID)
	if err != nil {
		return err
	}
	defer rows.Close()
	var item backlog.Item
	for rows.Next() {
		prev, payload, err := scan(rows)
		if err != nil {
			return err
		}
		if prev.Version == e.Version {
			if prev.Kind == e.Kind && payload == string(data) {
				return nil
			}
			return ErrConflict
		}
		if err = item.Apply(prev); err != nil {
			return err
		}
	}
	if err = rows.Err(); err != nil {
		return err
	}
	if e.Version != item.Version+1 {
		return ErrConflict
	}
	if err = item.Apply(e); err != nil {
		return err
	}
	_, err = tx.ExecContext(ctx, "INSERT INTO relay_events(stream,version,kind,payload) VALUES (?,?,?,?)", e.ID, e.Version, e.Kind, string(data))
	if err != nil {
		return err
	}
	return tx.Commit()
}
func scan(rows *sql.Rows) (backlog.Event, string, error) {
	var e backlog.Event
	var data string
	if err := rows.Scan(&e.ID, &e.Version, &e.Kind, &data); err != nil {
		return e, data, err
	}
	return e, data, json.Unmarshal([]byte(data), &e.Proposal)
}

// Read builds a disposable projection. The local pilot has one small backlog.
func (s *Store) Read(ctx context.Context) (backlog.Board, error) {
	b := backlog.Board{Items: []backlog.Item{}}
	rows, err := s.db.QueryContext(ctx, "SELECT stream,version,kind,payload FROM relay_events ORDER BY seq")
	if err != nil {
		return b, err
	}
	defer rows.Close()
	pos := map[string]int{}
	for rows.Next() {
		e, _, err := scan(rows)
		if err != nil {
			return b, err
		}
		n, ok := pos[e.ID]
		if !ok {
			n = len(b.Items)
			pos[e.ID] = n
			b.Items = append(b.Items, backlog.Item{})
		}
		if err = b.Items[n].Apply(e); err != nil {
			return b, err
		}
	}
	return b, rows.Err()
}

func (s *Store) Product(ctx context.Context) (backlog.Board, error) {
	b, err := s.Read(ctx)
	if err != nil {
		return b, err
	}
	err = s.db.QueryRowContext(ctx, "SELECT item FROM jamlow_selection WHERE slot=1").Scan(&b.Selected)
	if errors.Is(err, sql.ErrNoRows) {
		err = nil
	}
	return b, err
}

func (s *Store) Pick(ctx context.Context, id string) error {
	result, err := s.db.ExecContext(ctx, "INSERT OR REPLACE INTO jamlow_selection(slot,item) SELECT 1,stream FROM relay_events WHERE stream=? AND version=1", id)
	if err != nil {
		return err
	}
	if n, err := result.RowsAffected(); err != nil || n != 1 {
		return ErrConflict
	}
	return nil
}
