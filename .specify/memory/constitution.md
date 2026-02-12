# TODO List Constitution

## Core Principles

### I. Code Quality
- 使用 black 格式化
- 使用 mypy 进行类型检查
- 使用 flake8 进行代码检查
- 所有公共函数必须有类型注解
- 复杂逻辑必须添加注释（解释"为什么"而非"是什么"）

### II. Test-First Development
- TDD 是不可协商的
- 先编写测试，再实现
- 单元测试覆盖率 ≥ 80%
- 关键业务逻辑必须有集成测试

### III. Simple Project Structure
- 使用 ≤ 3 个主要组件
- 避免过度工程化
- 直接使用框架特性
- 不进行"未来化"（future-proofing）

### IV. Integration-First Testing
- 优先使用真实数据源（腾讯/东方财富）而非 mock
- 优先使用真实 SQLite 而非 mock
- 合约测试在实现前完成
- 回测使用历史数据

### V. Feishu Integration
- Token 刷新机制（预判 + 失败重试）
- 支持卡片消息
- Material Design 风格适配
- 任务执行前 5 分钟提醒
- 任务完成时通知

## Additional Constraints

### Technology Stack
- Python 3.12+
- Click for CLI interface
- SQLite for data persistence (sqlite3 module)
- Feishu API for notifications (requests, token refresh)
- Material Design cards
- No external dependencies except Click, pytest, and requests

### Project Structure
```
src/
├── db/              # SQLite 数据库
├── models/           # 数据模型
├── notifications/     # 飞书推送模块
├── cli/             # CLI 接口
└── tests/           # 测试
```

### Configuration
- `config/settings.yaml` - Feishu 配置、提醒时间
- 环境变量支持（.env）

## Development Workflow

### Code Review
- 所有代码通过 PR 提交
- PR 必须包含：
  - 变更说明
  - 测试结果
  - 回测报告（如果适用）

### Testing Requirements
- 单元测试：pytest
- 集成测试：真实数据源
- 回测验证：历史数据

## Governance

**Version**: 1.0.0 | **Ratified**: 2026-02-12 | **Last Amended**: N/A

### Amendment Process
对本宪法的修订需要：
- 明确记录变更理由
- 项目维护者审核和批准
- 向后兼容性评估

### Compliance Review
- 所有 PR/Reviews 必须验证一致性
- 复杂性必须证明
- 使用 [GUIDANCE_FILE] 进行运行时开发指导

---

## Feishu Integration Details

### Token Refresh Strategy
```python
class FeishuTokenManager:
    def get_token(self) -> str:
        # 如果 token 过期或未设置，自动刷新
        if self.token is None or self._is_expired():
            self._refresh_token()

    def _is_expired(self) -> bool:
        # 提前 5 分钟刷新（安全缓冲）
        buffer_seconds = 300
        return time.time() >= (self.expires_at - buffer_seconds)

    def _refresh_token(self) -> None:
        # 刷新 token
        # Token 有效期 2 小时
        self.expires_at = time.time() + 7200
```

### Card Message Format
```python
{
    "msg_type": "interactive",
    "content": {
        "config": {"wide_screen_mode": True},
        "elements": [
            # 卡片头部
            {"tag": "div", "style": {"background_color": "#FF9800"}},
            
            # 分隔线
            {"tag": "hr"},
            
            # 任务描述
            {"tag": "div", "text": {"tag": "lark_md", "content": "..."}},
            
            # 时间/状态
            {"tag": "div", "text": {"tag": "lark_md", "content": "..."}}
        ]
    }
}
```

### Material Design Style
- 主色：`#FF9800`（橙色提醒） / `#4CAF50`（绿色完成）
- 文字颜色：`#000000` / `#666666`
- 间距：16px / 8px 网格
- 圆角：4px
- 卡片布局：头部 + 分隔线 + 主体 + 时间
