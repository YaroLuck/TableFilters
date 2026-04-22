export interface Category {
  id: number;
  name: string;
  code: string;
}

export interface Product {
  id: number;
  name: string;
  category: Category;
  status: string;
  is_active: boolean;
  price: string;
  created_at: string;
}
