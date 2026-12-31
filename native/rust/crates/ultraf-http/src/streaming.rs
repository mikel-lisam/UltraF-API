use crate::body::Body;

pub struct Stream {
    chunks: Vec<Body>,
    position: usize,
}

impl Stream {
    pub fn new(chunks: Vec<Body>) -> Self { Self { chunks, position: 0 } }
    pub fn next(&mut self) -> Option<Body> {
        let chunk = self.chunks.get(self.position).cloned();
        self.position += usize::from(chunk.is_some());
        chunk
    }
}
