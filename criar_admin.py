"""
Script para criar conta de administrador
"""

from services import ServicoPersistencia, GestorUtilizadores

# Inicializa os serviços
persistencia = ServicoPersistencia()
gestor_utilizadores = GestorUtilizadores(persistencia)

# Verifica se já existe um admin
utilizadores = gestor_utilizadores.listar_utilizadores()
admin_existe = any(u.e_admin() for u in utilizadores)

if admin_existe:
    print("❌ Já existe um administrador no sistema!")
    print("\nUtilizadores existentes:")
    for u in utilizadores:
        perfil_texto = "👑 ADMIN" if u.e_admin() else "👤 Normal"
        print(f"  - {u.get_nome()} ({u.get_email()}) - {perfil_texto}")
else:
    # Criar administrador
    print("🔧 A criar conta de administrador...")
    
    nome = "Administrador"
    email = "admin@calendario.pt"
    password = "admin123"
    
    try:
        gestor_utilizadores.registar_utilizador(nome, email, password, perfil="admin")
        print("✅ Conta de administrador criada com sucesso!\n")
        print("📋 Credenciais:")
        print(f"   Email: {email}")
        print(f"   Password: {password}")
        print(f"   Perfil: Administrador")
        print("\n🚀 Pode agora fazer login no sistema!")
    except ValueError as e:
        print(f"❌ Erro ao criar administrador: {e}")
