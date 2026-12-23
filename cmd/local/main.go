package main

import (
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"github.com/daidaiiro-519/agentic-scrum/internal/backlog"
	"github.com/daidaiiro-519/agentic-scrum/internal/sqlite"
	"github.com/daidaiiro-519/agentic-scrum/internal/transport"
	"github.com/modelcontextprotocol/go-sdk/mcp"
	"io"
	"log"
	"os"
	"path/filepath"
)

func main() {
	path := flag.String("db", "", "SQLite file (default ~/.relay/backlog.db)")
	flag.Parse()
	if *path == "" {
		home, err := os.UserHomeDir()
		if err != nil {
			log.Fatal(err)
		}
		*path = filepath.Join(home, ".relay", "backlog.db")
		if flag.NArg() > 0 {
			*path = filepath.Join(home, ".jamlow", "continuity.sqlite3")
		}
	}
	readOnly := flag.Arg(0) == "resume" || flag.Arg(0) == "backlog"
	if readOnly {
		if _, err := os.Stat(*path); os.IsNotExist(err) {
			if flag.Arg(0) == "backlog" {
				fmt.Println(`{"items":[]}`)
			} else {
				json.NewEncoder(os.Stdout).Encode(sqlite.State{})
			}
			return
		}
	} else if err := os.MkdirAll(filepath.Dir(*path), 0700); err != nil {
		log.Fatal(err)
	}
	var store *sqlite.Store
	var err error
	if flag.NArg() > 0 {
		store, err = sqlite.OpenJournal(*path, readOnly)
	} else {
		store, err = sqlite.Open(*path)
	}
	if err != nil {
		log.Fatal(err)
	}
	defer store.Close()
	if flag.NArg() > 0 {
		var state any
		ctx := context.Background()
		switch flag.Arg(0) {
		case "propose":
			var proposal backlog.Proposal
			d := json.NewDecoder(os.Stdin)
			d.DisallowUnknownFields()
			if d.Decode(&proposal) != nil || d.Decode(new(any)) != io.EOF {
				log.Fatal("候補のJSONを確認してください")
			}
			event, e := proposal.First()
			if e != nil {
				log.Fatal(e)
			}
			if e = store.Append(ctx, event); e != nil {
				log.Fatal(e)
			}
			fallthrough
		case "backlog":
			state, err = store.Product(ctx)
		case "resume":
			state, err = store.Resume(ctx)
		case "save":
			var input sqlite.Save
			d := json.NewDecoder(os.Stdin)
			d.DisallowUnknownFields()
			if err = d.Decode(&input); err != nil || d.Decode(new(any)) != io.EOF {
				log.Fatal("保存するJSONを確認してください")
			}
			state, err = store.Record(ctx, input)
		case "view":
			log.Fatal(serveView(store))
		case "mcp":
			if err := transport.Journal(store).Run(ctx, &mcp.StdioTransport{}); err != nil {
				log.Fatal(err)
			}
			return
		default:
			log.Fatal("usage: jamlow [-db path] resume|save|view|mcp|backlog|propose")
		}
		if err != nil {
			log.Fatal(err)
		}
		if err = json.NewEncoder(os.Stdout).Encode(state); err != nil {
			log.Fatal(err)
		}
		return
	}
	if err := transport.Server(store).Run(context.Background(), &mcp.StdioTransport{}); err != nil {
		log.Print(err)
		os.Exit(1)
	}
}
