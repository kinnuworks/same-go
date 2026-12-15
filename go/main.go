// Command goside runs the Go half of every Same Go experiment under real Go and
// prints the results as JSON, with the Go version that produced them. The Gno half
// of each experiment is the same snippet, run by the chain.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"runtime"
)

type result struct {
	ID     string `json:"id"`
	Result string `json:"result"`
}

func main() {
	out := struct {
		GoVersion string   `json:"go_version"`
		Results   []result `json:"results"`
	}{GoVersion: runtime.Version()}
	for _, e := range experiments {
		out.Results = append(out.Results, result{e.id, e.run()})
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	if err := enc.Encode(out); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
