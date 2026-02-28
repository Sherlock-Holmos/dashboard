import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './style.css'
import App from './App.vue'
import router from './router'

const setupMocks = async () => {
	if (import.meta.env.VITE_USE_MOCK === 'true') {
		const { worker } = await import('./mocks/browser')
		await worker.start({
			onUnhandledRequest: 'bypass'
		})
	}
}

setupMocks().finally(() => {
	createApp(App).use(ElementPlus).use(router).mount('#app')
})
