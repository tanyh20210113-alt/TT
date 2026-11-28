# 恢复版钢箱梁 Gazebo 模型

来源：桌面 steel beam_recover.max，使用 3ds Max 2026 导出。
尺寸：2.2 × 6.0 × 1.94 米，沿用原场景毫米单位换算，未额外缩放。
静态模型，包含视觉网格和网格碰撞，统一钢灰色材质。Z 轴向上，底部置于 Z=0。
38020 个三角形，无退化面。原 MAX 文件未改写。

将本目录复制到 Linux 的 ~/.gazebo/models/steel_beam_recover_gazebo 后运行：

```bash
gazebo --verbose ~/.gazebo/models/steel_beam_recover_gazebo/preview.world
```

也可从 Gazebo Insert 列表添加 Steel Beam Recover。
model.sdf、model.config 和 meshes/steel_beam.stl 是模型加载文件。
preview.png 是最终网格预览，并非 Gazebo 截图。
已检查 XML、网格索引及 STL 文件长度，本机未进行 Gazebo 实际加载测试。

