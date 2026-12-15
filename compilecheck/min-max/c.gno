// habit: The min and max builtins pick the smaller or larger value (Go 1.21)
package minmax

func F(a, b int) int {
	return min(a, b) + max(a, b)
}
