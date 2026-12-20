// Package transport exposes Relay through MCP. It does not launch development.
package transport

import (
	"context"
	"github.com/daidaiiro-519/agentic-scrum/internal/backlog"
	"github.com/daidaiiro-519/agentic-scrum/ui"
	"github.com/modelcontextprotocol/go-sdk/mcp"
)

const URI = "ui://relay/backlog-v1.html"
const mime = "text/html;profile=mcp-app"

func Server(store backlog.Store) *mcp.Server {
	s := mcp.NewServer(&mcp.Implementation{Name: "relay", Version: "0.1.0"}, nil)
	s.AddResource(&mcp.Resource{URI: URI, Name: "Relay backlog", MIMEType: mime}, func(context.Context, *mcp.ReadResourceRequest) (*mcp.ReadResourceResult, error) {
		return &mcp.ReadResourceResult{Contents: []*mcp.ResourceContents{{URI: URI, MIMEType: mime, Text: ui.HTML}}}, nil
	})
	tool := func(name, description string) *mcp.Tool {
		closed := false
		hints := &mcp.ToolAnnotations{ReadOnlyHint: name == "relay_inbox", DestructiveHint: &closed, OpenWorldHint: &closed, IdempotentHint: true}
		return &mcp.Tool{Name: name, Description: description, Annotations: hints, Meta: mcp.Meta{"ui": map[string]any{"resourceUri": URI}, "openai/outputTemplate": URI}}
	}
	mcp.AddTool(s, tool("relay_inbox", "Read the local backlog of candidates, deferred ideas and PBIs."), func(ctx context.Context, _ *mcp.CallToolRequest, _ struct{}) (*mcp.CallToolResult, backlog.Board, error) {
		b, err := store.Read(ctx)
		return nil, b, err
	})
	write := func(ctx context.Context, e backlog.Event, err error) (*mcp.CallToolResult, backlog.Board, error) {
		if err == nil {
			err = store.Append(ctx, e)
		}
		if err != nil {
			return nil, backlog.Board{}, err
		}
		b, err := store.Read(ctx)
		return nil, b, err
	}
	mcp.AddTool(s, tool("relay_propose", "Save a candidate with a new stable ID when asked. Does not adopt or start work."), func(ctx context.Context, _ *mcp.CallToolRequest, p backlog.Proposal) (*mcp.CallToolResult, backlog.Board, error) {
		e, err := p.First()
		return write(ctx, e, err)
	})
	decision := tool("relay_decide", "Record the PO's explicit adopt or defer action in the app. Does not start work.")
	decision.Meta = mcp.Meta{"ui": map[string]any{"visibility": []string{"app"}}}
	mcp.AddTool(s, decision, func(ctx context.Context, _ *mcp.CallToolRequest, d backlog.Decision) (*mcp.CallToolResult, backlog.Board, error) {
		e, err := d.Next()
		return write(ctx, e, err)
	})
	return s
}
