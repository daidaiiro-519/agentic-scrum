package sqlite

import (
	"context"
	"errors"
	"path/filepath"
	"testing"

	"github.com/daidaiiro-519/agentic-scrum/internal/backlog"
)

func TestCompetingProcesses(t *testing.T) {
	ctx := context.Background()
	db := filepath.Join(t.TempDir(), "two clients #1.db")
	open := func() *Store {
		s, err := Open(db)
		if err != nil {
			t.Fatal(err)
		}
		t.Cleanup(func() { s.Close() })
		return s
	}
	a, b := open(), open()
	event, err := (backlog.Proposal{ID: "test", Title: "title", Outcome: "goal", Criterion: "check"}).First()
	if err != nil {
		t.Fatal(err)
	}
	if err = a.Append(ctx, event); err != nil {
		t.Fatal(err)
	}
	if err = b.Append(ctx, event); err != nil {
		t.Fatal(err)
	}
	events := []backlog.Event{}
	for _, action := range []string{"adopt", "defer"} {
		e, err := (backlog.Decision{ID: "test", Version: 1, Action: action}).Next()
		if err != nil {
			t.Fatal(err)
		}
		events = append(events, e)
	}
	start := make(chan struct{})
	results := make(chan error, 2)
	for i, s := range []*Store{a, b} {
		go func() { <-start; results <- s.Append(ctx, events[i]) }()
	}
	close(start)
	var wins, conflicts int
	for range 2 {
		err := <-results
		switch {
		case err == nil:
			wins++
		case errors.Is(err, ErrConflict):
			conflicts++
		default:
			t.Fatal(err)
		}
	}
	if wins != 1 || conflicts != 1 {
		t.Fatal(wins, conflicts)
	}
	reopened := open()
	board, err := reopened.Read(ctx)
	if err != nil || len(board.Items) != 1 || board.Items[0].Version != 2 {
		t.Fatal(board, err)
	}
	winner := 0
	if board.Items[0].Status == "deferred" {
		winner = 1
	}
	if err = a.Append(ctx, events[winner]); err != nil {
		t.Fatal(err)
	}
	invalid, _ := (backlog.Decision{ID: "test", Version: 2, Action: "defer"}).Next()
	if err = a.Append(ctx, invalid); err == nil {
		t.Fatal("invalid transition accepted")
	}
}
