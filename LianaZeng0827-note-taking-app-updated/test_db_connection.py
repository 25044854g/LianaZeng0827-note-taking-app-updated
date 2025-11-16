from src.database.supabase_client import supabase
from dotenv import load_dotenv

def test_supabase_connection():
    try:
        # 测试插入数据
        test_user = {
            "username": "test_user",
            "email": "test@example.com"
        }
        
        # 插入测试用户
        response = supabase.table('users').insert(test_user).execute()
        print("成功插入测试用户！")
        
        # 查询用户
        response = supabase.table('users').select("*").execute()
        print(f"用户表中的记录数: {len(response.data)}")
        
        # 删除测试用户
        supabase.table('users').delete().eq("username", "test_user").execute()
        print("成功删除测试用户！")
        
        print("Supabase 连接测试成功！")
        return True
    except Exception as e:
        print(f"Supabase 连接失败: {str(e)}")
        return False

if __name__ == "__main__":
    load_dotenv()
    print("正在测试 Supabase 连接...")
    test_supabase_connection()