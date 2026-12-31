//! Small native primitives used by the Python package.
//!
//! The extension deliberately does not embed a Python interpreter.  Request
//! execution remains in the Python application; this crate provides reusable
//! native path primitives and runtime metadata.

use pyo3::prelude::*;
use pyo3::types::{PyDict, PyModule};

fn normalize(path: &str) -> String {
    let mut result = String::from("/");
    for segment in path.split('/').filter(|segment| !segment.is_empty()) {
        if result.len() > 1 {
            result.push('/');
        }
        result.push_str(segment);
    }
    result
}

#[pyfunction]
fn available() -> bool {
    true
}

#[pyfunction]
fn version() -> &'static str {
    env!("CARGO_PKG_VERSION")
}

#[pyfunction]
fn request_handle<'py>(request: &Bound<'py, PyDict>) -> PyResult<Bound<'py, PyDict>> {
    // Keep the bridge contract explicit: request execution stays in Python,
    // while the native module provides a stable handoff for future primitives.
    Ok(request.clone())
}

#[pyfunction]
fn normalize_path(path: &str) -> String {
    normalize(path)
}

fn match_parts<'py>(
    py: Python<'py>,
    pattern: &str,
    path: &str,
) -> PyResult<Option<Bound<'py, PyDict>>> {
    let pattern_parts: Vec<&str> = pattern.split('/').filter(|part| !part.is_empty()).collect();
    let path_parts: Vec<&str> = path.split('/').filter(|part| !part.is_empty()).collect();
    if pattern_parts.len() != path_parts.len() {
        return Ok(None);
    }
    let values = PyDict::new(py);
    for (expected, actual) in pattern_parts.iter().zip(path_parts.iter()) {
        if expected.starts_with('{') && expected.ends_with('}') {
            let parameter = &expected[1..expected.len() - 1];
            let (name, converter) = parameter
                .split_once(':')
                .map_or((parameter, "str"), |(name, converter)| (name, converter));
            if name.is_empty() {
                return Err(pyo3::exceptions::PyValueError::new_err(
                    "route parameter name cannot be empty",
                ));
            }
            if converter == "int" && actual.parse::<i64>().is_err() {
                return Ok(None);
            }
            if converter == "float" && actual.parse::<f64>().is_err() {
                return Ok(None);
            }
            values.set_item(name, *actual)?;
        } else if expected != actual {
            return Ok(None);
        }
    }
    Ok(Some(values))
}

#[pyfunction]
fn match_route<'py>(
    py: Python<'py>,
    pattern: &str,
    path: &str,
) -> PyResult<Option<Bound<'py, PyDict>>> {
    match_parts(py, pattern, path)
}

#[pyfunction]
fn runtime_info<'py>(py: Python<'py>) -> PyResult<Bound<'py, PyDict>> {
    let values = PyDict::new(py);
    values.set_item("implementation", "rust")?;
    values.set_item("version", env!("CARGO_PKG_VERSION"))?;
    Ok(values)
}

#[pymodule]
fn _native(module: &Bound<'_, PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(available, module)?)?;
    module.add_function(wrap_pyfunction!(version, module)?)?;
    module.add_function(wrap_pyfunction!(request_handle, module)?)?;
    module.add_function(wrap_pyfunction!(normalize_path, module)?)?;
    module.add_function(wrap_pyfunction!(match_route, module)?)?;
    module.add_function(wrap_pyfunction!(runtime_info, module)?)?;
    Ok(())
}
