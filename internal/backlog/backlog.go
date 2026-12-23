// Package backlog defines the lifecycle of one candidate. Adoption never starts work.
package backlog

import (
	"context"
	"errors"
	"strings"
	"unicode/utf8"
)

const (
	Proposed = "CandidateProposed"
	Deferred = "CandidateDeferred"
	Adopted  = "CandidateAdopted"
)

type Proposal struct {
	Context   string `json:"context,omitempty"`
	Preview   string `json:"preview,omitempty"`
	Question  string `json:"question,omitempty"`
	ID        string `json:"id" jsonschema:"Stable unique candidate ID. Reuse for retries."`
	Title     string `json:"title"`
	Outcome   string `json:"outcome" jsonschema:"What should change for the user?"`
	Criterion string `json:"criterion" jsonschema:"One observable acceptance example."`
}
type Decision struct {
	ID      string `json:"id"`
	Version int    `json:"version"`
	Action  string `json:"action" jsonschema:"adopt or defer"`
}
type Event struct {
	ID       string
	Version  int
	Kind     string
	Proposal *Proposal
}
type Item struct {
	Proposal
	Version int    `json:"version"`
	Status  string `json:"status"`
}
type Board struct {
	Selected string `json:"selected,omitempty"`
	Items    []Item `json:"items"`
}

func (p Proposal) First() (Event, error) {
	for _, v := range []string{p.ID, p.Title, p.Outcome, p.Criterion} {
		if strings.TrimSpace(v) == "" || utf8.RuneCountInString(v) > 500 {
			return Event{}, errors.New("各項目は1〜500文字で入力してください")
		}
	}
	for _, v := range []string{p.Context, p.Preview, p.Question} {
		if utf8.RuneCountInString(v) > 500 {
			return Event{}, errors.New("説明は500文字以内にしてください")
		}
	}
	if strings.TrimSpace(p.ID) != p.ID || len(p.ID) > 128 {
		return Event{}, errors.New("IDは前後の空白を除き128バイト以内にしてください")
	}
	return Event{p.ID, 1, Proposed, &p}, nil
}
func (d Decision) Next() (Event, error) {
	var kind string
	switch d.Action {
	case "adopt":
		kind = Adopted
	case "defer":
		kind = Deferred
	default:
		return Event{}, errors.New("unknown action")
	}
	return Event{d.ID, d.Version + 1, kind, nil}, nil
}

// Apply is used for both command validation and replay.
func (i *Item) Apply(e Event) error {
	if e.Version != i.Version+1 || (i.Version > 0 && i.ID != e.ID) {
		return errors.New("unexpected event version or ID")
	}
	switch {
	case i.Version == 0 && e.Kind == Proposed && e.Proposal != nil && e.ID == e.Proposal.ID:
		i.Proposal = *e.Proposal
		i.Status = "candidate"
	case i.Status == "candidate" && e.Kind == Deferred:
		i.Status = "deferred"
	case (i.Status == "candidate" || i.Status == "deferred") && e.Kind == Adopted:
		i.Status = "pbi"
	default:
		return errors.New("この状態では操作できません")
	}
	i.Version = e.Version
	return nil
}

type Store interface {
	Append(context.Context, Event) error
	Read(context.Context) (Board, error)
}
