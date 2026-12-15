// habit: math/big handles integers of any size
package mathbig

import "math/big"

func F() string {
	return big.NewInt(1).String()
}
