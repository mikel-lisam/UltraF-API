export interface SchemaDocument { openapi: string; info: { title: string; version: string }; paths: Record<string, Record<string, unknown>>; components?: Record<string, unknown>; }
export interface RouteInfo { path: string; methods: string[]; name: string; }
