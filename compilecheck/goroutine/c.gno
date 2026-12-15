// habit: go f() starts a goroutine
package goroutine

func Start(f func()) { go f() }
