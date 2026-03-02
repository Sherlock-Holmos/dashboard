import { createApp } from 'vue'
import 'element-plus/es/components/message/style/css'
import 'element-plus/es/components/message-box/style/css'
import 'element-plus/es/components/notification/style/css'
import 'element-plus/es/components/loading/style/css'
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
	createApp(App).use(router).mount('#app')
})
