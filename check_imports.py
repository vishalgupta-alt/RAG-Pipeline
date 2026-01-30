try:
    from langchain_classic.chains import ConversationalRetrievalChain
    print("Found in langchain_classic.chains")
except ImportError as e:
    print(f"Not in langchain_classic.chains: {e}")

import pkgutil
import langchain
print("Submodules in langchain:")
for submodule in pkgutil.iter_modules(langchain.__path__):
    print(submodule.name)
