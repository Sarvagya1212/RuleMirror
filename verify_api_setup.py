"""
API Configuration Verification Script for RuleMirror
Checks Google Gemini API setup and suggests fixes
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment
load_dotenv()

def print_header(title):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70 + "\n")


def check_env_file():
    """Check if .env file exists and has required variables."""
    print_header("STEP 1: Environment File Check")
    
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ .env file NOT FOUND")
        print("\n📝 ACTION REQUIRED:")
        print("1. Create .env file in project root")
        print("2. Add the following content:\n")
        print("GOOGLE_API_KEY=your_api_key_here")
        print("CHROMA_DB_DIR=./chroma_db_data")
        print("CHUNK_SIZE=1000")
        print("CHUNK_OVERLAP=200")
        print("EMBEDDING_MODEL=models/text-embedding-004")
        return False
    
    print("✅ .env file found")
    
    # Check for API key
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("❌ GOOGLE_API_KEY not set in .env")
        print("\n📝 ACTION REQUIRED:")
        print("1. Get API key from: https://makersuite.google.com/app/apikey")
        print("2. Add to .env: GOOGLE_API_KEY=your_actual_key")
        return False
    
    # Check if key looks valid (basic format check)
    if len(api_key) < 30:
        print("⚠️  GOOGLE_API_KEY looks too short (might be invalid)")
        print(f"   Current length: {len(api_key)} characters")
        print("   Expected: 39+ characters")
        return False
    
    if api_key == "your_api_key_here" or api_key == "your_google_api_key_here":
        print("❌ GOOGLE_API_KEY is still placeholder text")
        print("\n📝 ACTION REQUIRED:")
        print("Replace placeholder with real API key from Google AI Studio")
        return False
    
    print(f"✅ GOOGLE_API_KEY found ({len(api_key)} characters)")
    print(f"   Key preview: {api_key[:10]}...{api_key[-5:]}")
    return True


def test_api_connection():
    """Test basic API connectivity."""
    print_header("STEP 2: API Connection Test")
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        api_key = os.getenv("GOOGLE_API_KEY")
        
        # Test different model names
        models_to_test = [
            "gemini-1.5-flash",
            "gemini-1.5-pro",
            "gemini-pro",
            "gemini-2.0-flash-2024-06-20",
            "gemini-2.5-flash"
        ]
        
        for model_name in models_to_test:
            print(f"\nTesting model: {model_name}...", end=" ")
            try:
                llm = ChatGoogleGenerativeAI(
                    model=model_name,
                    google_api_key=api_key,
                    temperature=0.1
                )
                
                # Simple test query
                response = llm.invoke("Say 'API working' if you can read this.")
                
                print("✅ SUCCESS")
                print(f"   Response: {response.content[:50]}...")
                print(f"\n🎉 WORKING MODEL FOUND: {model_name}")
                print(f"\n📝 ACTION REQUIRED:")
                print(f"Update backend/rag_engine.py to use: model=\"{model_name}\"")
                return model_name
                
            except Exception as e:
                error_msg = str(e)
                if "404" in error_msg or "NOT_FOUND" in error_msg:
                    print("❌ Model not found")
                elif "401" in error_msg or "UNAUTHENTICATED" in error_msg:
                    print("❌ Authentication failed (invalid API key)")
                    break
                elif "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
                    print("⚠️  Rate limit hit (but API key works!)")
                    print(f"\n✅ API KEY IS VALID (just rate limited)")
                    print(f"   Working model: {model_name}")
                    return model_name
                else:
                    print(f"❌ Error: {error_msg[:100]}")
        
        print("\n❌ No working model found")
        return None
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("\n📝 ACTION REQUIRED:")
        print("pip install langchain-google-genai")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None


def test_embeddings():
    """Test embedding API."""
    print_header("STEP 3: Embedding API Test")
    
    try:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        
        api_key = os.getenv("GOOGLE_API_KEY")
        embedding_model = os.getenv("EMBEDDING_MODEL", "models/text-embedding-004")
        
        print(f"Testing embeddings with: {embedding_model}...", end=" ")
        
        embeddings = GoogleGenerativeAIEmbeddings(
            model=embedding_model,
            google_api_key=api_key
        )
        
        # Test embedding
        test_text = "This is a test sentence."
        result = embeddings.embed_query(test_text)
        
        print("✅ SUCCESS")
        print(f"   Embedding dimension: {len(result)}")
        return True
        
    except Exception as e:
        error_msg = str(e)
        print(f"❌ FAILED: {error_msg[:100]}")
        
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg:
            print("\n⚠️  Rate limit hit (but API works!)")
            return True
        
        return False


def test_chromadb():
    """Test ChromaDB initialization."""
    print_header("STEP 4: ChromaDB Test")
    
    try:
        import chromadb
        print("✅ ChromaDB package installed")
        
        # Test initialization
        chroma_dir = os.getenv("CHROMA_DB_DIR", "./chroma_db_data")
        print(f"   Database directory: {chroma_dir}")
        
        # Create directory if needed
        os.makedirs(chroma_dir, exist_ok=True)
        print("✅ Database directory ready")
        
        return True
        
    except ImportError:
        print("❌ ChromaDB not installed")
        print("\n📝 ACTION REQUIRED:")
        print("pip install chromadb")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_backend_imports():
    """Test if backend modules can be imported."""
    print_header("STEP 5: Backend Module Import Test")
    
    modules_to_test = [
        ("backend.vector_store", ["initialize_db", "add_document_to_db"]),
        ("backend.rag_engine", ["retrieve_context", "audit_clause", "assess_severity"]),
        ("backend.prompts", ["get_audit_prompt", "SENIOR_LEGAL_OFFICER_PERSONA"]),
        ("backend.api_interface", ["perform_audit", "ingest_document"])
    ]
    
    all_passed = True
    
    for module_name, functions in modules_to_test:
        try:
            print(f"\nTesting {module_name}...", end=" ")
            module = __import__(module_name, fromlist=functions)
            
            for func_name in functions:
                if not hasattr(module, func_name):
                    print(f"❌ Missing: {func_name}")
                    all_passed = False
                    break
            else:
                print("✅ OK")
                
        except Exception as e:
            print(f"❌ Error: {str(e)[:50]}")
            all_passed = False
    
    return all_passed


def generate_report(results):
    """Generate final report with recommendations."""
    print_header("FINAL REPORT")
    
    print("Test Results:")
    for test, status in results.items():
        icon = "✅" if status else "❌"
        print(f"  {icon} {test}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 ALL SYSTEMS GO!")
        print("\nYou can now run:")
        print("  python test_backend.py")
        print("  python tests/run_adversarial_tests.py")
    else:
        print("\n⚠️  ISSUES DETECTED")
        print("\nRecommended Actions:")
        
        if not results.get("Environment"):
            print("1. Fix .env file (see STEP 1 above)")
        
        if not results.get("API Connection"):
            print("2. Get valid API key from: https://makersuite.google.com/app/apikey")
            print("3. Verify API key has Gemini access enabled")
        
        if not results.get("Embeddings"):
            print("4. Check embedding model name in .env")
        
        if not results.get("ChromaDB"):
            print("5. Install ChromaDB: pip install chromadb")
        
        if not results.get("Backend Imports"):
            print("6. Check for import errors in backend files")
            print("7. Ensure all __init__.py files exist")


def main():
    """Run all verification checks."""
    print("\n" + "=" * 70)
    print("  🔍 RULEMIRROR API VERIFICATION TOOL")
    print("=" * 70)
    print("\nThis script will check your setup and identify issues.\n")
    
    results = {}
    
    # Run checks
    results["Environment"] = check_env_file()
    
    if results["Environment"]:
        working_model = test_api_connection()
        results["API Connection"] = working_model is not None
        
        if working_model:
            print(f"\n💡 TIP: Use this model in your code:")
            print(f"   model=\"{working_model}\"")
        
        results["Embeddings"] = test_embeddings()
    else:
        results["API Connection"] = False
        results["Embeddings"] = False
    
    results["ChromaDB"] = test_chromadb()
    results["Backend Imports"] = test_backend_imports()
    
    # Generate report
    generate_report(results)
    
    print("\n" + "=" * 70)
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Verification interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Critical error: {e}")
        sys.exit(1)