import type { Plugin } from 'vite';
export declare function parseInkVariables(source: string): Record<string, boolean | number | string>;
export declare function compileInk(source: string, file?: string): { json: string; variables: Record<string, boolean | number | string>; warnings: string[] };
export declare function inkPlugin(): Plugin;
