import { createRouter, createWebHistory } from 'vue-router'
import Layout from '@/components/Layout.vue'

const routes = [
  {
    path: '/',
    component: Layout,
    children: [
      {
        path: '',
        redirect: '/doc'
      },
      {
        path: '/doc',
        name: 'doc',
        component: () => import('@/views/doc/DocConverterView.vue'),
        meta: { title: '文档转换' }
      },
      {
        path: '/sql',
        name: 'sql',
        component: () => import('@/views/sql/SqlGeneratorView.vue'),
        meta: { title: 'SQL生成' }
      },
      {
        path: '/print',
        name: 'print',
        component: () => import('@/views/print/PrintDebugView.vue'),
        meta: { title: '票版调试' }
      },
      {
        path: '/schedule',
        name: 'schedule',
        component: () => import('@/views/schedule/ScheduleCheckView.vue'),
        meta: { title: '排期检查' }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  document.title = (to.meta.title as string) || 'TeamTools'
  next()
})

export default router