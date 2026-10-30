# Minimal step-by-step trace of rANS
def debug_rans():
    SCALE_BITS = 12
    M = 1 << SCALE_BITS # 4096
    L = 1 << 16 # 65536
    
    # 2 symbols: 0 and 1, freqs 2048, 2048
    freqs = [2048, 2048]
    cum = [0, 2048, 4096]
    
    symbols = [0, 1, 0, 0, 1]
    
    state = L
    out = []
    
    # Encode backwards
    for s in reversed(symbols):
        f = freqs[s]
        c = cum[s]
        max_x = ((L >> SCALE_BITS) << 16) * f
        while state >= max_x:
            out.append(state & 0xffff)
            state >>= 16
        state = ((state // f) << SCALE_BITS) + (state % f) + c
        print(f"Enc s={s}, state={state}")
        
    print(f"Final state: {state}")
    
    # Decoder
    # Decode forwards
    for exp_s in symbols:
        slot = state & (M - 1)
        s = 0 if slot < 2048 else 1
        print(f"Dec slot={slot}, s={s}, exp={exp_s}")
        f = freqs[s]
        c = cum[s]
        state = f * (state >> SCALE_BITS) + (slot - c)
        while state < L and out:
            w = out.pop()
            state = (state << 16) | w
            print(f"Renorm state={state}")
            
    print(f"End state: {state}, match={symbols}")

debug_rans()
