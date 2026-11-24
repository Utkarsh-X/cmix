use std::io::{self, Read, Write};
use std::time::Instant;

const TOK_PREFIX: u8 = 0x1F;

pub const XML_TRANSFORMS: &[(&[u8], u8)] = &[
    (b"<text xml:space=\"preserve\">", 0x01),
    (b"</text>", 0x02),
    (b"<contributor>", 0x03),
    (b"</contributor>", 0x04),
    (b"<revision>", 0x05),
    (b"</revision>", 0x06),
    (b"<timestamp>", 0x07),
    (b"</timestamp>", 0x08),
    (b"<username>", 0x09),
    (b"</username>", 0x0A),
    (b"<minor />", 0x0B),
];

pub struct XmlFilterReader<R: Read> {
    inner: R,
    lookahead: [u8; 32],
    lookahead_len: usize,
    eof: bool,
}

impl<R: Read> XmlFilterReader<R> {
    pub fn new(inner: R) -> Self {
        Self {
            inner,
            lookahead: [0; 32],
            lookahead_len: 0,
            eof: false,
        }
    }

    fn fill_lookahead(&mut self) -> io::Result<()> {
        while !self.eof && self.lookahead_len < 32 {
            let mut byte = [0u8; 1];
            let n = self.inner.read(&mut byte)?;
            if n == 0 {
                self.eof = true;
                break;
            }
            self.lookahead[self.lookahead_len] = byte[0];
            self.lookahead_len += 1;
        }
        Ok(())
    }

    fn advance(&mut self, n: usize) {
        if n >= self.lookahead_len {
            self.lookahead_len = 0;
        } else {
            self.lookahead.copy_within(n..self.lookahead_len, 0);
            self.lookahead_len -= n;
        }
    }
}

impl<R: Read> Read for XmlFilterReader<R> {
    fn read(&mut self, buf: &mut [u8]) -> io::Result<usize> {
        if buf.is_empty() {
            return Ok(0);
        }

        let mut out_idx = 0;
        while out_idx < buf.len() {
            self.fill_lookahead()?;
            if self.lookahead_len == 0 {
                break;
            }

            // Check if first byte is escape prefix
            if self.lookahead[0] == TOK_PREFIX {
                if out_idx + 2 <= buf.len() {
                    buf[out_idx] = TOK_PREFIX;
                    buf[out_idx + 1] = TOK_PREFIX;
                    out_idx += 2;
                    self.advance(1);
                    continue;
                } else {
                    // Buffer too small for 2-byte escape, flush next time
                    break;
                }
            }

            // Check XML tag matches
            let mut matched = false;
            for &(tag, tok) in XML_TRANSFORMS {
                if self.lookahead_len >= tag.len() && &self.lookahead[..tag.len()] == tag {
                    if out_idx + 2 <= buf.len() {
                        buf[out_idx] = TOK_PREFIX;
                        buf[out_idx + 1] = tok;
                        out_idx += 2;
                        self.advance(tag.len());
                        matched = true;
                        break;
                    } else {
                        // Buffer full
                        return Ok(out_idx);
                    }
                }
            }

            if !matched {
                buf[out_idx] = self.lookahead[0];
                out_idx += 1;
                self.advance(1);
            }
        }

        Ok(out_idx)
    }
}

pub struct XmlFilterWriter<W: Write> {
    inner: W,
    in_escape: bool,
}

impl<W: Write> XmlFilterWriter<W> {
    pub fn new(inner: W) -> Self {
        Self {
            inner,
            in_escape: false,
        }
    }
}

impl<W: Write> Write for XmlFilterWriter<W> {
    fn write(&mut self, buf: &[u8]) -> io::Result<usize> {
        for &b in buf {
            if self.in_escape {
                self.in_escape = false;
                if b == TOK_PREFIX {
                    self.inner.write_all(&[TOK_PREFIX])?;
                } else {
                    let mut matched = false;
                    for &(tag, tok) in XML_TRANSFORMS {
                        if tok == b {
                            self.inner.write_all(tag)?;
                            matched = true;
                            break;
                        }
                    }
                    if !matched {
                        self.inner.write_all(&[TOK_PREFIX, b])?;
                    }
                }
            } else if b == TOK_PREFIX {
                self.in_escape = true;
            } else {
                self.inner.write_all(&[b])?;
            }
        }
        Ok(buf.len())
    }

    fn flush(&mut self) -> io::Result<()> {
        if self.in_escape {
            self.inner.write_all(&[TOK_PREFIX])?;
            self.in_escape = false;
        }
        self.inner.flush()
    }
}

fn main() {
    println!("[*] Testing Streaming XML Preprocessor Round-Trip...");

    // Test on 1MB enwik8 slice
    let test_path = "corpora/enwik8/enwik8_1mb";
    if let Ok(raw_data) = std::fs::read(test_path) {
        println!("    Testing on '{}' ({} bytes)...", test_path, raw_data.len());
        
        let t0 = Instant::now();
        // 1. Streaming Encode
        let mut reader = XmlFilterReader::new(&raw_data[..]);
        let mut encoded = Vec::new();
        reader.read_to_end(&mut encoded).expect("Encode failed");
        let dt_enc = t0.elapsed();
        
        println!("    Encoded size: {} bytes ({:+.2}%) in {:.3}s ({:.1} MB/s)",
            encoded.len(),
            (encoded.len() as f64 / raw_data.len() as f64 - 1.0) * 100.0,
            dt_enc.as_secs_f64(),
            (raw_data.len() as f64 / 1048576.0) / dt_enc.as_secs_f64()
        );

        // 2. Streaming Decode
        let t1 = Instant::now();
        let mut decoded = Vec::new();
        let mut writer = XmlFilterWriter::new(&mut decoded);
        writer.write_all(&encoded).expect("Decode failed");
        writer.flush().expect("Flush failed");
        let dt_dec = t1.elapsed();

        println!("    Decoded size: {} bytes in {:.3}s ({:.1} MB/s)",
            decoded.len(),
            dt_dec.as_secs_f64(),
            (decoded.len() as f64 / 1048576.0) / dt_dec.as_secs_f64()
        );

        assert_eq!(raw_data, decoded, "FATAL: Streaming round-trip mismatch!");
        println!("    PASS: 100% BIT-EXACT STREAMING ROUND-TRIP VERIFIED!");
    } else {
        println!("    Warning: could not read '{}'", test_path);
    }
}
