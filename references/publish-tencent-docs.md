# 腾讯文档发布指南

## 创建文档

使用腾讯文档 MCP 工具 `mcp__tencent-docs__create_smartcanvas_by_mdx`:

```
DeferExecuteTool(
  toolName="mcp__tencent-docs__create_smartcanvas_by_mdx",
  params={
    "title": "文档标题",
    "mdx": "<Markdown内容>",
    "content_format": "markdown"
  }
)
```

### 注意事项

1. **一步创建**: 支持直接传入完整Markdown内容,无需先创建空文档再追加
2. **格式**: `content_format` 必须设为 `"markdown"`
3. **长度**: 无明确长度限制,实测20KB+内容可一次创建成功
4. **链接**: Markdown中的URL会自动渲染为可点击链接
5. **表格**: 支持Markdown表格语法
6. **图片**: 不支持直接嵌入图片URL,需在文中注明"点击原文链接查看图片"

### 返回值

创建成功后返回包含 `url` 和 `file_id` 的对象:
- `url`: 腾讯文档链接
- `file_id`: 文件ID,用于后续操作

### 输出链接格式

向用户展示链接时,附加 `_fid` 参数:
```
https://docs.qq.com/aio/DXXXXX?_fid=<file_id>
```

## 飞书文档 (备选)

飞书创建文档较繁琐,不推荐:
1. 飞书API创建文档时**不支持带内容创建**,需先创建空文档再分段追加
2. `lark-cli docs +create` 频繁报错 (exit code 1)
3. Markdown格式解析严格,表格和复杂格式容易失败

如必须使用飞书,参考 lark-doc skill 的XML格式追加方案。
