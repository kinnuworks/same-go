// Command goside runs the Go half of every Same Go experiment under real Go and
// prints the results as JSON, with the Go version that produced them. The Gno half
// of each experiment is the same snippet, run by the chain.
package main

import (
	"encoding/json"
	"fmt"
	"os"
	"runtime"
	"sort"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"
)

type result struct {
	ID     string `json:"id"`
	Result string `json:"result"`
}

func catch(f func() string) (out string) {
	defer func() {
		if r := recover(); r != nil {
			switch v := r.(type) {
			case error:
				out = "panic: " + v.Error()
			case string:
				out = "panic: " + v
			default:
				out = "panic: (other value)"
			}
		}
	}()
	return f()
}

var experiments = []struct {
	id  string
	run func() string
}{
	{"map-order", func() string {
		// Insert three keys, then read the map back 50 times.
		seen := map[string]bool{}
		for i := 0; i < 50; i++ {
			m := map[string]int{}
			for _, k := range []string{"c", "a", "b", "e", "d"} {
				m[k] = 1
			}
			var order []string
			for k := range m {
				order = append(order, k)
			}
			seen[strings.Join(order, " ")] = true
		}
		if len(seen) == 1 {
			for k := range seen {
				return "same order every time: " + k
			}
		}
		return "order changes between loops"
	}},
	{"int8-overflow", func() string {
		var x int8 = 127
		x++
		return strconv.Itoa(int(x))
	}},
	{"int-size", func() string {
		return strconv.Itoa(strconv.IntSize) + " bits"
	}},
	{"divide-by-zero", func() string {
		return catch(func() string {
			a, b := 1, 0
			return strconv.Itoa(a / b)
		})
	}},
	{"nil-map-write", func() string {
		return catch(func() string {
			var m map[string]int
			m["a"] = 1
			return "no panic"
		})
	}},
	{"append-alias", func() string {
		a := make([]int, 3, 10)
		b := append(a, 1)
		c := append(a, 2)
		_ = c
		return strconv.Itoa(b[3])
	}},
	{"string-len", func() string {
		return strconv.Itoa(len("héllo")) + " bytes, " + strconv.Itoa(utf8.RuneCountInString("héllo")) + " runes"
	}},
	{"range-string", func() string {
		var idx []string
		for i := range "héllo" {
			idx = append(idx, strconv.Itoa(i))
		}
		return strings.Join(idx, " ")
	}},
	{"defer-order", func() string {
		var out []string
		func() {
			for i := 1; i <= 3; i++ {
				defer func(n int) { out = append(out, strconv.Itoa(n)) }(i)
			}
		}()
		return strings.Join(out, " ")
	}},
	{"recover-named-return", func() string {
		f := func() (n int) {
			defer func() {
				if recover() != nil {
					n = 42
				}
			}()
			panic("boom")
		}
		return strconv.Itoa(f())
	}},
	{"loop-var-capture", func() string {
		var fs []func() int
		for i := 0; i < 3; i++ {
			fs = append(fs, func() int { return i })
		}
		var out []string
		for _, f := range fs {
			out = append(out, strconv.Itoa(f()))
		}
		return strings.Join(out, " ")
	}},
	{"nil-interface", func() string {
		type T struct{}
		var p *T
		var i interface{} = p
		return strconv.FormatBool(i != nil)
	}},
	{"float-const-sum", func() string {
		// Untyped constants are added exactly, before any float64 exists.
		return strconv.FormatFloat(0.1+0.2, 'g', -1, 64)
	}},
	{"float-var-sum", func() string {
		a, b := 0.1, 0.2
		return strconv.FormatFloat(a+b, 'g', -1, 64)
	}},
	{"array-copy", func() string {
		a := [3]int{1, 2, 3}
		b := a
		b[0] = 9
		return strconv.Itoa(a[0])
	}},
	{"struct-equal", func() string {
		type P struct{ X, Y int }
		return strconv.FormatBool(P{1, 2} == P{1, 2})
	}},
	{"sort-strings", func() string {
		s := []string{"pear", "Apple", "fig"}
		sort.Strings(s)
		return strings.Join(s, " ")
	}},
	{"iota", func() string {
		const (
			A = iota * 10
			B
			C
		)
		return strconv.Itoa(A) + " " + strconv.Itoa(B) + " " + strconv.Itoa(C)
	}},
	{"time-now-twice", func() string {
		a := time.Now()
		time.Sleep(2 * time.Millisecond)
		b := time.Now()
		return "second call later: " + strconv.FormatBool(b.After(a))
	}},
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
