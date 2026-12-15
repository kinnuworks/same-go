// habit: slices.Sort sorts a slice in place (Go 1.21)
package slicessort

import "slices"

func F(s []int) {
	slices.Sort(s)
}
