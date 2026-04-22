import type { Product } from "../types/products";

interface ResultsListProps {
  products: Product[];
  loading: boolean;
}

export function ResultsList({ products, loading }: ResultsListProps) {
  if (loading) {
    return <div className="empty-state">Loading products...</div>;
  }

  if (products.length === 0) {
    return <div className="empty-state">No products match the current filters.</div>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Category</th>
            <th>Status</th>
            <th>Active</th>
            <th>Price</th>
            <th>Created</th>
          </tr>
        </thead>
        <tbody>
          {products.map((product) => (
            <tr key={product.id}>
              <td>{product.name}</td>
              <td>{product.category.name}</td>
              <td>{product.status}</td>
              <td>{product.is_active ? "Yes" : "No"}</td>
              <td>{product.price}</td>
              <td>{product.created_at}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
