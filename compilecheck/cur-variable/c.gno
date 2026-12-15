// habit: A local variable named cur, short for current
package curvar

func Last(xs []int) int {
	cur := 0
	for _, x := range xs {
		cur = x
	}
	return cur
}
