export interface Entry {
  url: string;
  notion_timestamp: string | null;
  title: string;
}

export interface Filters {
  arxiv: boolean;
  ai: boolean;
}
