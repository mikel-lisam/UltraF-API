use crate::route::Route;
use std::collections::HashMap;

pub struct Matcher;

impl Matcher {
    pub fn match_route<'a>(
        routes: &'a [Route],
        method: &str,
        path: &str,
    ) -> Option<(&'a Route, HashMap<String, String>)> {
        routes
            .iter()
            .find_map(|route| route.matches(method, path).map(|params| (route, params)))
    }
}
