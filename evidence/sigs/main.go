// Command sigs prints what a task shows the model for one package: its doc
// comment and its exported declarations with function bodies removed. It reads
// .gno files (Go syntax) given as arguments and skips test files.
package main

import (
	"bytes"
	"fmt"
	"go/ast"
	"go/parser"
	"go/printer"
	"go/token"
	"os"
	"strings"
)

func main() {
	fset := token.NewFileSet()
	var doc []string
	var out bytes.Buffer
	for _, path := range os.Args[1:] {
		if strings.HasSuffix(path, "_test.gno") || strings.HasSuffix(path, "_filetest.gno") {
			continue
		}
		f, err := parser.ParseFile(fset, path, nil, parser.ParseComments)
		if err != nil {
			fmt.Fprintln(os.Stderr, err)
			os.Exit(1)
		}
		if f.Doc != nil {
			doc = append(doc, strings.TrimSpace(f.Doc.Text()))
		}
		for _, d := range f.Decls {
			switch d := d.(type) {
			case *ast.FuncDecl:
				if !d.Name.IsExported() {
					continue
				}
				if d.Recv != nil && len(d.Recv.List) > 0 && !exportedRecv(d.Recv.List[0].Type) {
					continue
				}
				d.Body = nil
				if d.Doc != nil {
					for _, l := range strings.Split(strings.TrimSpace(d.Doc.Text()), "\n") {
						out.WriteString("// " + l + "\n")
					}
				}
				d.Doc = nil
				printer.Fprint(&out, fset, d)
				out.WriteString("\n\n")
			case *ast.GenDecl:
				if d.Tok == token.IMPORT {
					continue
				}
				var keep []ast.Spec
				for _, s := range d.Specs {
					switch s := s.(type) {
					case *ast.TypeSpec:
						if s.Name.IsExported() {
							keep = append(keep, s)
						}
					case *ast.ValueSpec:
						for _, n := range s.Names {
							if n.IsExported() {
								keep = append(keep, s)
								break
							}
						}
					}
				}
				if len(keep) == 0 {
					continue
				}
				d.Specs = keep
				printer.Fprint(&out, fset, d)
				out.WriteString("\n\n")
			}
		}
	}
	fmt.Println(strings.Join(doc, "\n\n"))
	fmt.Println("---")
	fmt.Print(out.String())
}

func exportedRecv(e ast.Expr) bool {
	switch t := e.(type) {
	case *ast.StarExpr:
		return exportedRecv(t.X)
	case *ast.Ident:
		return t.IsExported()
	case *ast.IndexExpr:
		return exportedRecv(t.X)
	}
	return false
}
