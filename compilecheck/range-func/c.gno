// habit: for x := range seq ranges over an iterator function (Go 1.23)
package rangefunc

func seq(yield func(int) bool) {
	for i := 0; i < 3; i++ {
		if !yield(i) {
			return
		}
	}
}

func F() int {
	t := 0
	for x := range seq {
		t += x
	}
	return t
}
