// habit: for i := range 10 counts from 0 to 9 (Go 1.22)
package rangeint

func F() int {
	t := 0
	for i := range 10 {
		t += i
	}
	return t
}
