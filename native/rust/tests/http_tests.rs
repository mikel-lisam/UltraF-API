use ultraf_http::{request::Request, response::Response};

#[test]
fn http_request_and_response_are_compatible() {
    let request = Request::new("get", "/health").with_body("ping");
    let response = Response::text(200, request.body.text());
    assert_eq!(response.status, 200);
    assert_eq!(response.body.text(), "ping");
}
