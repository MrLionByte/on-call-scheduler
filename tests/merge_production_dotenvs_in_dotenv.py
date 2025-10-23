def merge(output_file, files_to_merge):
    """
    Merge multiple dotenv files into one.
    Always add a newline after each file's content.
    """
    with open(output_file, "w") as out:
        for f in files_to_merge:
            content = open(f).read()
            out.write(content)
            out.write("\n")
