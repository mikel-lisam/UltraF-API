#[derive(Debug, Clone, Default)]
pub struct Query {
    pub table: String,
    pub columns: Vec<String>,
    pub where_clause: Option<String>,
}

impl Query {
    pub fn select(table: impl Into<String>) -> Self {
        Self {
            table: table.into(),
            ..Self::default()
        }
    }
    pub fn sql(&self) -> String {
        let columns = if self.columns.is_empty() {
            "*".into()
        } else {
            self.columns.join(",")
        };
        let mut sql = format!("SELECT {} FROM {}", columns, self.table);
        if let Some(where_clause) = &self.where_clause {
            sql.push_str(&format!(" WHERE {}", where_clause));
        }
        sql
    }
}
