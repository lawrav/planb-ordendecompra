import { createBrowserRouter } from 'react-router-dom'
import { Layout } from './Layout'
import { RequireAuth } from './RequireAuth'
import { RequirePermission } from './RequirePermission'
import { LoginPage } from '../features/auth/LoginPage'
import { HomePage } from '../features/home/HomePage'
import { UsersPage } from '../features/users/UsersPage'
import { PurchaseOrderDetailPage } from '../features/purchase_orders/PurchaseOrderDetailPage'
import { PurchaseOrderEditPage } from '../features/purchase_orders/PurchaseOrderEditPage'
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
          {
            element: <RequirePermission permission="users:list" />,
            children: [{ path: 'users', element: <UsersPage /> }],
          },
          {
            element: <RequirePermission permission="purchase_orders:create" />,
            children: [
              { path: 'purchase-orders/nueva', element: <PurchaseOrderFormPage /> },
            ],
          },
          {
            element: <RequirePermission permission="purchase_orders:update" />,
            children: [
              {
                path: 'purchase-orders/:purchaseOrderId/editar',
                element: <PurchaseOrderEditPage />,
              },
            ],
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
