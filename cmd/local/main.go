package main

import (
	"context"
	"flag"
	"github.com/daidaiiro-519/agentic-scrum/internal/sqlite"
	"github.com/daidaiiro-519/agentic-scrum/internal/transport"
	"github.com/modelcontextprotocol/go-sdk/mcp"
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
	}
	if err := os.MkdirAll(filepath.Dir(*path), 0700); err != nil {
		log.Fatal(err)
	}
	store, err := sqlite.Open(*path)
	if err != nil {
		log.Fatal(err)
	}
	defer store.Close()
	if err := transport.Server(store).Run(context.Background(), &mcp.StdioTransport{}); err != nil {
		log.Print(err)
		os.Exit(1)
	}
}
