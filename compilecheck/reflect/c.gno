// habit: reflect inspects a value's type at run time
package reflect

import "reflect"

func Kind(v any) string { return reflect.TypeOf(v).Kind().String() }
