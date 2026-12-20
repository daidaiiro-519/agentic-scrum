package ui

import _ "embed"

//go:generate npm run build
//go:embed dist/index.html
var HTML string
