package sqlite

import (
	"context"
	"database/sql"
	"encoding/json"
	"errors"
	"strings"
	"unicode/utf8"
)

// One private project per database. Revisions cover both content and focus.
type Note struct {
	Item     string `json:"item"`
	Title    string `json:"title"`
	Decision string `json:"decision"`
	Next     string `json:"next"`
	Harness  string `json:"harness,omitempty"`
}
type State struct {
	Revision int    `json:"revision"`
	Focus    string `json:"focus"`
	Note     *Note  `json:"note,omitempty"`
}
type Save struct {
	Expected       int  `json:"expected"`
	Confirm        bool `json:"confirm"`
	IncludeHarness bool `json:"includeHarness"`
	Note           Note `json:"note"`
}
type Focus struct {
	Expected int    `json:"expected"`
	Item     string `json:"item"`
	Focus    string `json:"focus"`
}

func latest(row *sql.Row) (State, error) {
	var s State
	var raw string
	err := row.Scan(&s.Revision, &s.Focus, &raw)
	if errors.Is(err, sql.ErrNoRows) {
		return State{}, nil
	}
	if err != nil {
		return State{}, err
	}
	err = json.Unmarshal([]byte(raw), &s.Note)
	return s, err
}

const readLast = "SELECT revision,focus,note FROM jamlow_journal ORDER BY revision DESC LIMIT 1"

func (s *Store) Resume(ctx context.Context) (State, error) {
	return latest(s.db.QueryRowContext(ctx, readLast))
}
func (s *Store) Record(ctx context.Context, in Save) (State, error) {
	if !in.Confirm || in.IncludeHarness != (in.Note.Harness != "") {
		return State{}, errors.New("保存の確認と、作り方の記録範囲が必要です")
	}
	fields := []string{in.Note.Item, in.Note.Title, in.Note.Decision, in.Note.Next}
	if in.IncludeHarness {
		fields = append(fields, in.Note.Harness)
	}
	for _, v := range fields {
		if strings.TrimSpace(v) == "" || utf8.RuneCountInString(v) > 1000 {
			return State{}, errors.New("各項目は1〜1000文字で指定してください")
		}
	}
	return s.change(ctx, in.Expected, func(state *State) error {
		if state.Note == nil || state.Note.Item != in.Note.Item || state.Focus == "harness" && !in.IncludeHarness {
			state.Focus = "product"
		}
		state.Note = &in.Note
		return nil
	}, "record")
}
func (s *Store) Select(ctx context.Context, in Focus) (State, error) {
	return s.change(ctx, in.Expected, func(state *State) error {
		if state.Note == nil || state.Note.Item != in.Item || (in.Focus != "product" && in.Focus != "none" && !(in.Focus == "harness" && state.Note.Harness != "")) {
			return errors.New("対象を選び直してください")
		}
		state.Focus = in.Focus
		return nil
	}, "focus")
}
func (s *Store) change(ctx context.Context, expected int, apply func(*State) error, kind string) (State, error) {
	tx, err := s.db.BeginTx(ctx, nil)
	if err != nil {
		return State{}, err
	}
	defer tx.Rollback()
	st, err := latest(tx.QueryRowContext(ctx, readLast))
	if err != nil {
		return State{}, err
	}
	if st.Revision != expected {
		return State{}, ErrConflict
	}
	if err = apply(&st); err != nil {
		return State{}, err
	}
	data, err := json.Marshal(st.Note)
	if err != nil {
		return State{}, err
	}
	st.Revision++
	_, err = tx.ExecContext(ctx, "INSERT INTO jamlow_journal(revision,kind,focus,note) VALUES(?,?,?,?)", st.Revision, kind, st.Focus, string(data))
	if err != nil {
		return State{}, err
	}
	return st, tx.Commit()
}
