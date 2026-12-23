# -*- coding: utf-8 -*-
"""18 类时尚检测模型定义与类别信息（训练、推理、GUI 共用）。"""
import torchvision
from torchvision.models.detection.faster_rcnn import FastRCNNPredictor

CLASSES = [
    'top', 'jacket', 'coat', 'dress', 'jumpsuit', 'pants', 'shorts', 'skirt',
    'shoe', 'socks_tights', 'bag', 'belt', 'hat', 'glasses', 'headwear',
    'glove', 'watch', 'scarf',
]
NAME_CN = {
    'top': '上衣', 'jacket': '夹克', 'coat': '大衣', 'dress': '连衣裙',
    'jumpsuit': '连体裤', 'pants': '裤子', 'shorts': '短裤', 'skirt': '裙子',
    'shoe': '鞋', 'socks_tights': '袜/打底裤', 'bag': '包', 'belt': '腰带',
    'hat': '帽子', 'glasses': '眼镜', 'headwear': '头饰', 'glove': '手套',
    'watch': '手表', 'scarf': '围巾',
}
# 固定颜色（BGR），供 OpenCV 可视化
COLORS = {
    'top': (200, 120, 40), 'jacket': (60, 140, 220), 'coat': (30, 90, 180),
    'dress': (180, 60, 200), 'jumpsuit': (150, 100, 50), 'pants': (50, 160, 90),
    'shorts': (80, 190, 120), 'skirt': (160, 90, 220), 'shoe': (40, 180, 180),
    'socks_tights': (140, 140, 60), 'bag': (200, 80, 80), 'belt': (70, 70, 200),
    'hat': (190, 130, 60), 'glasses': (90, 90, 90), 'headwear': (210, 110, 160),
    'glove': (60, 170, 170), 'watch': (120, 80, 160), 'scarf': (30, 120, 210),
}


def build_detector(num_classes=19, pretrained_coco=False, checkpoint=None, map_location='cpu'):
    """构建 18 类 Faster R-CNN（MobileNetV3-Large + FPN）检测模型。"""
    if pretrained_coco:
        weights = torchvision.models.detection.FasterRCNN_MobileNet_V3_Large_FPN_Weights.COCO_V1
        model = torchvision.models.detection.fasterrcnn_mobilenet_v3_large_fpn(weights=weights)
        in_features = model.roi_heads.box_predictor.cls_score.in_features
        model.roi_heads.box_predictor = FastRCNNPredictor(in_features, num_classes)
    else:
        model = torchvision.models.detection.fasterrcnn_mobilenet_v3_large_fpn(
            weights=None, weights_backbone=None, num_classes=num_classes)
    if checkpoint:
        state = torch_load(checkpoint, map_location)
        if isinstance(state, dict) and 'model_state_dict' in state:
            state = state['model_state_dict']
        model.load_state_dict(state)
    return model


def torch_load(path, map_location='cpu'):
    import torch
    return torch.load(path, map_location=map_location, weights_only=False)