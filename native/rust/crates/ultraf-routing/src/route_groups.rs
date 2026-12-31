pub struct RouteGroup {
    pub prefix: String,
    pub routes: Vec<String>,
}

impl RouteGroup {
    pub fn new(prefix: impl Into<String>) -> Self {
        Self {
            prefix: prefix.into(),
            routes: Vec::new(),
        }
    }
    pub fn add(&mut self, path: impl Into<String>) {
        self.routes.push(format!("{}{}", self.prefix, path.into()));
    }
}
