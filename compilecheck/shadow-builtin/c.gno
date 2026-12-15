// habit: You can name a variable len
package shadowbuiltin

func Count(xs []int) int {
	len := 0
	for range xs {
		len++
	}
	return len
}
