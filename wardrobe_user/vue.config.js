const { defineConfig } = require('@vue/cli-service')
module.exports = defineConfig({
  transpileDependencies: true,
  devServer: {
    port: 7070,
    proxy: {
      '/wardrobe_back': {
        target: 'http://localhost:8080',
        changeOrigin: true,
        pathRewrite: { '^/wardrobe_back': '' }
      }
    }
  },
  lintOnSave: false//关闭语法检查
})