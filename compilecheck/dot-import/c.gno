// habit: import . brings a package's names into scope
package dotimport

import . "strings"

func Up(s string) string { return ToUpper(s) }
