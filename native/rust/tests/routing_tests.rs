use ultraf_routing::{route::Route, router::Router};

#[test]
fn router_matches_typed_path_parameters() {
    let mut router = Router::new();
    router.add(Route::new("/items/{id}", "GET"));
    let (_, params) = router
        .match_request("GET", "/items/42")
        .expect("route should match");
    assert_eq!(params.get("id").map(String::as_str), Some("42"));
}
