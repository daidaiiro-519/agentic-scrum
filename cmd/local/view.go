package main

import (
	"crypto/rand"
	"encoding/json"
	"fmt"
	"github.com/daidaiiro-519/agentic-scrum/internal/backlog"
	"io"
	"net"
	"net/http"
	"time"

	"github.com/daidaiiro-519/agentic-scrum/internal/sqlite"
	"github.com/daidaiiro-519/agentic-scrum/ui"
)

// Private companion for a local chat without an installed MCP client.
// No general MCP relay, transcript ingestion or journal writes over HTTP.
func viewHandler(store *sqlite.Store, host, base string) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Cache-Control", "no-store")
		w.Header().Set("Referrer-Policy", "no-referrer")
		w.Header().Set("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
		if r.Host != host || (r.Header.Get("Origin") != "" && r.Header.Get("Origin") != "http://"+host) {
			http.NotFound(w, r)
			return
		}
		var state any
		var err error
		switch {
		case r.Method == "GET" && r.URL.Path == base:
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
			io.WriteString(w, ui.HTML)
			return
		case r.Method == "GET" && r.URL.Path == base+"resume":
			state, err = store.Resume(r.Context())
		case r.Method == "GET" && r.URL.Path == base+"backlog":
			state, err = store.Product(r.Context())
		case r.Method == "POST" && r.Header.Get("Origin") == "http://"+host && r.Header.Get("Content-Type") == "application/json":
			var focus sqlite.Focus
			var pick struct {
				ID string `json:"id"`
			}
			var decision backlog.Decision
			var in any
			switch r.URL.Path {
			case base + "focus":
				in = &focus
			case base + "pick":
				in = &pick
			case base + "decide":
				in = &decision
			default:
				http.NotFound(w, r)
				return
			}
			d := json.NewDecoder(http.MaxBytesReader(w, r.Body, 16384))
			d.DisallowUnknownFields()
			if d.Decode(in) != nil || d.Decode(new(any)) != io.EOF {
				http.Error(w, "invalid", 400)
				return
			}
			ctx := r.Context()
			switch in {
			case &focus:
				state, err = store.Select(ctx, focus)
			case &pick:
				err = store.Pick(ctx, pick.ID)
			case &decision:
				var event backlog.Event
				event, err = decision.Next()
				if err == nil {
					err = store.Append(ctx, event)
				}
			}
			if err == nil && in != &focus {
				state, err = store.Product(ctx)
			}
		default:
			http.NotFound(w, r)
			return
		}
		if err != nil {
			http.Error(w, "refresh", 409)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(state)
	})
}

func serveView(store *sqlite.Store) error {
	listener, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		return err
	}
	host, base := listener.Addr().String(), "/jamlow/"+rand.Text()+"/"
	fmt.Println("http://" + host + base)
	srv := http.Server{Handler: viewHandler(store, host, base), ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 10 * time.Second, WriteTimeout: 10 * time.Second, IdleTimeout: 30 * time.Second}
	return srv.Serve(listener)
}
