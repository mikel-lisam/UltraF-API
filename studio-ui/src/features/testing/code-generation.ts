import type { RequestDefinition } from '../../types/request';

export function generateCurl(request: RequestDefinition): string {
  const parts = ['curl', '-X', request.method, request.url];
  Object.entries(request.headers).forEach(([key, value]) => parts.push('-H', `${key}: ${value}`));
  if (request.body !== undefined) parts.push('--data', typeof request.body === 'string' ? request.body : JSON.stringify(request.body));
  return parts.map((part) => `'${part.replaceAll("'", "'\\''")}'`).join(' ');
}

export function generatePython(request: RequestDefinition): string {
  return `import requests\n\nresponse = requests.request(${JSON.stringify(request.method)}, ${JSON.stringify(request.url)}, headers=${JSON.stringify(request.headers)}, json=${JSON.stringify(request.body ?? null)})\nprint(response.status_code, response.text)\n`;
}

export function generateJavaScript(request: RequestDefinition): string {
  return `const response = await fetch(${JSON.stringify(request.url)}, { method: ${JSON.stringify(request.method)}, headers: ${JSON.stringify(request.headers)}, body: ${request.body === undefined ? 'undefined' : JSON.stringify(JSON.stringify(request.body))} });\nconsole.log(response.status, await response.text());\n`;
}
