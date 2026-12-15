// habit: os.Getenv reads the environment
package osgetenv

import "os"

func Home() string { return os.Getenv("HOME") }
