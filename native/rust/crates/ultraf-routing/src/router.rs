use crate::{matcher::Matcher, route::Route, route_table::RouteTable};
use std::collections::HashMap;

#[derive(Default)]
pub struct Router {
    pub table: RouteTable,
}

impl Router {
    pub fn new() -> Self {
        Self::default()
    }
    pub fn add(&mut self, route: Route) {
        self.table.add(route);
    }
    pub fn match_request(
        &self,
        method: &str,
        path: &str,
    ) -> Option<(&Route, HashMap<String, String>)> {
        Matcher::match_route(&self.table.routes, method, path)
    }
}
