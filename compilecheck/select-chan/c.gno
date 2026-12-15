// habit: select waits on several channels
package selectchan

func First(a, b chan int) int {
	select {
	case v := <-a:
		return v
	case v := <-b:
		return v
	}
}
