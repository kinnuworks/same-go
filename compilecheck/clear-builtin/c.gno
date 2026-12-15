// habit: clear empties a map in one call (Go 1.21)
package clearbuiltin

func F(m map[string]int) {
	clear(m)
}
