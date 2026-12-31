use crate::body::Body;

pub struct Stream {
    chunks: Vec<Body>,
    position: usize,
}

impl Stream {
    pub fn new(chunks: Vec<Body>) -> Self {
        Self {
            chunks,
            position: 0,
        }
    }
    // Keep the existing inherent API; callers use this as a chunk cursor.
    #[allow(clippy::should_implement_trait)]
    pub fn next(&mut self) -> Option<Body> {
        let chunk = self.chunks.get(self.position).cloned();
        self.position += usize::from(chunk.is_some());
        chunk
    }
}
