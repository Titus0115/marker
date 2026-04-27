#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PDF 转 Markdown 脚本
读取指定目录下的 PDF 文件，输出为 Markdown 格式
只输出 .md 文件，不输出其他格式
"""

import os
import sys
import argparse
from pathlib import Path


os.environ["GRPC_VERBOSITY"] = "ERROR"
os.environ["GLOG_minloglevel"] = "2"
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"


def setup_environment():
    """设置环境变量以避免多进程问题"""
    os.environ["MKL_DYNAMIC"] = "FALSE"
    os.environ["OMP_DYNAMIC"] = "FALSE"
    os.environ["OMP_NUM_THREADS"] = "2"
    os.environ["OPENBLAS_NUM_THREADS"] = "2"
    os.environ["MKL_NUM_THREADS"] = "2"


def convert_pdf_to_md(pdf_path: str, output_dir: str, disable_image_extraction: bool = False) -> bool:
    """
    将单个 PDF 文件转换为 Markdown
    
    Args:
        pdf_path: PDF 文件路径
        output_dir: 输出目录
        disable_image_extraction: 是否禁用图片提取
    
    Returns:
        是否转换成功
    """
    from marker.converters.pdf import PdfConverter
    from marker.models import create_model_dict
    from marker.output import text_from_rendered
    from marker.settings import settings
    
    try:
        pdf_path = os.path.abspath(pdf_path)
        output_dir = os.path.abspath(output_dir)
        
        os.makedirs(output_dir, exist_ok=True)
        
        config = {"extract_images": not disable_image_extraction}
        
        converter = PdfConverter(
            config=config,
            artifact_dict=create_model_dict(),
        )
        
        rendered = converter(pdf_path)
        
        text, ext, images = text_from_rendered(rendered)
        
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        md_file_path = os.path.join(output_dir, f"{base_name}.md")
        
        text = text.encode(settings.OUTPUT_ENCODING, errors="replace").decode(
            settings.OUTPUT_ENCODING
        )
        
        with open(md_file_path, "w+", encoding=settings.OUTPUT_ENCODING) as f:
            f.write(text)
        
        print(f"  已保存: {md_file_path}")
        return True
        
    except Exception as e:
        print(f"  错误: 转换 {pdf_path} 失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    parser = argparse.ArgumentParser(
        description="将指定目录下的 PDF 文件转换为 Markdown 格式",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python convert_pdfs.py --input_dir ./pdfs
  python convert_pdfs.py --input_dir ./pdfs --output_dir ./markdowns
  python convert_pdfs.py --input_dir ./pdfs --disable_image_extraction
        """
    )
    
    parser.add_argument(
        "--input_dir", "-i",
        type=str,
        required=True,
        help="包含 PDF 文件的输入目录"
    )
    
    parser.add_argument(
        "--output_dir", "-o",
        type=str,
        default=None,
        help="输出目录（默认为输入目录下的 markdown 文件夹）"
    )
    
    parser.add_argument(
        "--disable_image_extraction",
        action="store_true",
        default=False,
        help="禁用图片提取（只保留文本）"
    )
    
    args = parser.parse_args()
    
    input_dir = Path(args.input_dir).resolve()
    
    if not input_dir.exists():
        print(f"错误: 输入目录不存在: {input_dir}")
        sys.exit(1)
    
    if not input_dir.is_dir():
        print(f"错误: 输入路径不是目录: {input_dir}")
        sys.exit(1)
    
    if args.output_dir:
        output_dir = Path(args.output_dir).resolve()
    else:
        output_dir = input_dir / "markdown"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 60)
    print("PDF 转 Markdown 脚本")
    print("=" * 60)
    print(f"输入目录: {input_dir}")
    print(f"输出目录: {output_dir}")
    print(f"图片提取: {'禁用' if args.disable_image_extraction else '启用'}")
    print()
    
    pdf_files = list(input_dir.glob("*.pdf"))
    
    if not pdf_files:
        print("警告: 输入目录中没有找到 PDF 文件")
        sys.exit(0)
    
    print(f"找到 {len(pdf_files)} 个 PDF 文件:")
    for pdf in pdf_files:
        print(f"  - {pdf.name}")
    print()
    print("开始转换...")
    print("-" * 60)
    
    setup_environment()
    
    success_count = 0
    fail_count = 0
    
    for i, pdf_path in enumerate(pdf_files, 1):
        print(f"\n[{i}/{len(pdf_files)}] 处理: {pdf_path.name}")
        if convert_pdf_to_md(str(pdf_path), str(output_dir), args.disable_image_extraction):
            success_count += 1
        else:
            fail_count += 1
    
    print()
    print("=" * 60)
    print("转换完成!")
    print(f"  成功: {success_count} 个")
    print(f"  失败: {fail_count} 个")
    print(f"输出目录: {output_dir}")
    print("=" * 60)
    
    if fail_count > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
