// habit: Hash in pieces with sha256.New, then Write and Sum
package sha256new

import "crypto/sha256"

func F(parts []string) []byte {
	h := sha256.New()
	for _, p := range parts {
		h.Write([]byte(p))
	}
	return h.Sum(nil)
}
