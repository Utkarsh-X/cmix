use std::io::{self, Read, Write};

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

/// Streaming reversible XML filter reader.
/// Compacts frequent verbose Wikipedia XML boilerplate tags into 2-byte token sequences (`0x1F, tok`).
/// Escapes any raw `0x1F` occurrences to `0x1F, 0x1F`.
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

/// Streaming reversible XML filter writer.
/// Expands 2-byte token sequences (`0x1F, tok`) back to full XML strings,
/// and unescapes `0x1F, 0x1F` back to `0x1F`.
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

/// Auto-detect whether input sample has high density of Wikipedia XML structure
pub fn detect_xml_stream(sample: &[u8]) -> bool {
    let count_1f = sample.iter().filter(|&&b| b == TOK_PREFIX).count();
    if count_1f > 5 {
        return false; // Binary file with natural 0x1F bytes
    }
    let mut matches = 0;
    for &(tag, _) in XML_TRANSFORMS {
        if sample.windows(tag.len()).any(|w| w == tag) {
            matches += 1;
        }
    }
    matches >= 2
}

/// Measures the exact filtered length in bytes produced by XmlFilterReader over a stream.
pub fn count_xml_filtered_len<R: Read>(reader: R) -> io::Result<usize> {
    let mut filter = XmlFilterReader::new(reader);
    let mut buf = [0u8; 64 * 1024];
    let mut total = 0;
    loop {
        let n = filter.read(&mut buf)?;
        if n == 0 {
            break;
        }
        total += n;
    }
    Ok(total)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_streaming_xml_filter_invertible() {
        let input = b"<text xml:space=\"preserve\">Wikipedia Article</text>\n<contributor><username>Researcher</username></contributor>\x1fLiteral";
        let mut reader = XmlFilterReader::new(&input[..]);
        let mut encoded = Vec::new();
        reader.read_to_end(&mut encoded).unwrap();

        assert!(encoded.len() < input.len());

        let mut decoded = Vec::new();
        let mut writer = XmlFilterWriter::new(&mut decoded);
        writer.write_all(&encoded).unwrap();
        writer.flush().unwrap();

        assert_eq!(&decoded[..], &input[..]);
    }
}
