from helpdesk.pipeline import ask

question = "Will I get attendance condonation if I apply?"

result = ask(question)

print("\nAnswer:")
print(result["answer"])

print("\nSources:")
for source in result["sources"]:
    print(f"{source['doc']} - Page {source['page']}")

print("\nDon't know:", result["dont_know"])