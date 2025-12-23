import os
import datetime

# 1. 설정: 기본으로 제외할 폴더 (정확히 일치해야 함)
DEFAULT_EXCLUDE_DIRS = {
    '__pycache__', '.git', '.vscode', '.idea', '.antigravity', 
    'venv', 'env', 'node_modules', 'dist', 'build'
}

# 2. 설정: 포함할 파일 확장자
ALLOWED_EXTENSIONS = {
    '.py',      # Python
    '.html', '.css', '.js',  # Web
    '.json', '.yaml', '.yml', # Config
    '.md', '.txt',           # Docs
    '.sql'                   # Database
}

# 3. 설정: 기본으로 제외할 파일명 (정확히 일치해야 함)
DEFAULT_EXCLUDE_FILES = {'project_all_code.txt', 'package-lock.json'}

def is_excluded(name, exact_excludes, keyword_excludes):
    """
    이름이 제외 대상인지 확인하는 헬퍼 함수
    1. 정확히 일치하는 목록(Set)에 있는지 확인
    2. 키워드 목록(List) 중 하나라도 이름에 포함되어 있는지 확인
    """
    # 1. 정확한 이름 일치 체크
    if name in exact_excludes:
        return True
    
    # 2. 키워드 포함 여부 체크 (부분 일치)
    # 예: 'backup'이 키워드라면 'my_backup_v1'도 True 반환
    for keyword in keyword_excludes:
        if keyword in name:
            return True
            
    return False

def print_tree(startpath, outfile, exclude_dirs, exclude_files, exclude_keywords):
    """프로젝트 폴더 구조를 트리 형태로 파일에 기록합니다."""
    outfile.write(f"PROJECT STRUCTURE:\n")
    outfile.write(f"{'='*20}\n")
    
    for root, dirs, files in os.walk(startpath):
        # 제외할 폴더 필터링 (정확한 이름 OR 키워드 포함)
        dirs[:] = [d for d in dirs if not is_excluded(d, exclude_dirs, exclude_keywords)]
        
        level = root.replace(startpath, '').count(os.sep)
        indent = ' ' * 4 * (level)
        outfile.write(f"{indent}{os.path.basename(root)}/\n")
        subindent = ' ' * 4 * (level + 1)
        for f in files:
            _, ext = os.path.splitext(f)
            # 확장자 체크 AND (제외 파일 아님 AND 제외 키워드 없음)
            if ext in ALLOWED_EXTENSIONS and not is_excluded(f, exclude_files, exclude_keywords):
                outfile.write(f"{subindent}{f}\n")
    
    outfile.write(f"{'='*20}\n\n")

def aggregate_files(root_dir, output_file, additional_exclude_dirs=None, additional_exclude_files=None, exclude_keywords=None):
    """
    파일들을 하나로 합치는 메인 함수
    :param exclude_keywords: 이름에 이 단어가 포함되면 무조건 제외 (예: ['backup', 'spec'])
    """
    
    # 1. 폴더/파일 제외 목록 합치기
    final_exclude_dirs = DEFAULT_EXCLUDE_DIRS.copy()
    if additional_exclude_dirs:
        final_exclude_dirs.update(additional_exclude_dirs)

    final_exclude_files = DEFAULT_EXCLUDE_FILES.copy()
    if additional_exclude_files:
        final_exclude_files.update(additional_exclude_files)
        
    # 키워드 목록 (없으면 빈 리스트)
    final_keywords = exclude_keywords if exclude_keywords else []

    # 현재 실행 중인 스크립트와 출력 파일 자체 제외
    final_exclude_files.add(os.path.basename(__file__))
    final_exclude_files.add(os.path.basename(output_file))
    
    with open(output_file, 'w', encoding='utf-8') as outfile:
        # 2. 트리 구조 그리기
        print_tree(root_dir, outfile, final_exclude_dirs, final_exclude_files, final_keywords)
        
        # 3. 파일 내용 순회
        for root, dirs, files in os.walk(root_dir):
            # 폴더 필터링 (walk가 안으로 들어가지 않게 함)
            dirs[:] = [d for d in dirs if not is_excluded(d, final_exclude_dirs, final_keywords)]
            
            for file in files:
                _, ext = os.path.splitext(file)
                
                # 확장자 허용 여부 AND 제외 대상 여부(정확/키워드) 확인
                if ext in ALLOWED_EXTENSIONS and not is_excluded(file, final_exclude_files, final_keywords):
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, root_dir)
                    
                    outfile.write(f"\n{'='*50}\n")
                    outfile.write(f"FILE: {relative_path}\n")
                    outfile.write(f"{'='*50}\n\n")
                    
                    content = ""
                    try:
                        with open(file_path, 'r', encoding='utf-8') as infile:
                            content = infile.read()
                    except UnicodeDecodeError:
                        try:
                            with open(file_path, 'r', encoding='cp949') as infile:
                                content = infile.read()
                        except Exception as e:
                            content = f"Error reading file (Encoding issue): {e}"
                    except Exception as e:
                        content = f"Error reading file: {e}"
                        
                    outfile.write(content)
                    outfile.write("\n")

if __name__ == "__main__":
    project_root = os.path.dirname(os.path.abspath(__file__))
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    output_filename = f"project_all_code_{current_date}.txt"

    # ==========================================
    # [사용자 설정]
    # 1. 정확히 일치해야 제외 (폴더명, 파일명)
    # ==========================================
    user_exclude_dirs = {'logs', 'migrations','version'} 
    user_exclude_files = {'secrets.py','debug_log.txt'}

    # ==========================================
    # [사용자 설정] 중요!!
    # 2. 이 단어가 '포함'되어 있으면 무조건 제외 (부분 일치)
    # 예: 'backup' -> backup_v1, my_backup, db-backup 모두 제외
    # ==========================================
    user_keywords = ['backup', 'spec'] 

    print(f"작업 시작: {project_root}")
    print(f"제외 키워드(포함 시 제외): {user_keywords}")
    
    aggregate_files(
        project_root, 
        output_filename, 
        additional_exclude_dirs=user_exclude_dirs, 
        additional_exclude_files=user_exclude_files,
        exclude_keywords=user_keywords  # 키워드 리스트 전달
    )
    
    print(f"완료! '{output_filename}' 생성됨.")