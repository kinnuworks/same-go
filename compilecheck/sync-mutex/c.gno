// habit: sync.Mutex guards shared state
package syncmutex

import "sync"

var mu sync.Mutex

func Lock() {
	mu.Lock()
	mu.Unlock()
}
