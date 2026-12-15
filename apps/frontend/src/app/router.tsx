import { createBrowserRouter } from 'react-router-dom'
import { Layout } from './Layout'
import { RequireAuth } from './RequireAuth'
import { RequirePermission } from './RequirePermission'
import { LoginPage } from '../features/auth/LoginPage'
import { HomePage } from '../features/home/HomePage'
import { UsersPage } from '../features/users/UsersPage'
import { PurchaseOrderDetailPage } from '../features/purchase_orders/PurchaseOrderDetailPage'
import { PurchaseOrderFormPage } from '../features/purchase_orders/PurchaseOrderFormPage'
import { PurchaseOrdersPage } from '../features/purchase_orders/PurchaseOrdersPage'

export const router = createBrowserRouter([
  {
    path: '/',
    element: <Layout />,
    children: [
      { index: true, element: <HomePage /> },
      { path: 'login', element: <LoginPage /> },
      {
        element: <RequireAuth />,
        children: [
          { path: 'users', element: <UsersPage /> },
          {
            path: 'purchase-orders/nueva',
            element: <PurchaseOrderFormPage />,
          },
          {
            path: 'purchase-orders/:purchaseOrderId',
            element: <PurchaseOrderDetailPage />,
          },
          {
            element: <RequirePermission permission="purchase_orders:list" />,
            children: [{ path: 'purchase-orders', element: <PurchaseOrdersPage /> }],
          },
        ],
      },
    ],
  },
])
