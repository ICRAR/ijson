import argparse
import contextlib
import copy
import doctest
import sys
import textwrap
import pathlib
from docutils.core import publish_doctree

def is_code_block(node):
    return ( node.tagname == 'literal_block' and {"code", "python"} <= set(node.attributes["classes"]))

def is_setup_code_block(node):
    return is_code_block(node) and "setup" in node.attributes["classes"]

def is_teardown_code_block(node):
    return is_code_block(node) and "teardown" in node.attributes["classes"]

def is_example_code_block(node):
    return is_code_block(node) and not ({"setup", "teardown"} & set(node.attributes["classes"]))

@contextlib.contextmanager
def get_doc_tests(rst_file: pathlib.Path) -> list[doctest.DocTest]:
    doctree = publish_doctree(rst_file.read_text())
    setup_code_blocks = list(doctree.findall(condition=is_setup_code_block))
    code_blocks = list(doctree.findall(condition=is_example_code_block))
    teardown_code_blocks = list(doctree.findall(condition=is_teardown_code_block))

    globs = {}
    for block in setup_code_blocks:
        exec(block.astext(), globs)

    examples = [
        doctest.Example(block.astext(), want="", lineno=block.line)
        for block in code_blocks
    ]
    doctests = [doctest.DocTest(examples, globs, "all-tests", str(rst_file), None, None)]

    parser = doctest.DocTestParser()
    try:
        yield [
            parser.get_doctest(block.astext(), globs, f"test-{i}", str(rst_file), block.line) for i, block in enumerate(code_blocks)
        ]
    finally:
        for block in teardown_code_blocks:
            exec(block.astext(), globs)


def run_doctests_on_rst(rst_file: pathlib.Path):
    runner = doctest.DocTestRunner()
    with get_doc_tests(rst_file) as doctests:
        for doctest_ in doctests:
            try:
                runner.run(doctest_)
            except:
                pass
    runner.summarize(verbose=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="File to parse for code examples", type=pathlib.Path)
    args = parser.parse_args()
    run_doctests_on_rst(args.input)


if __name__ == "__main__":
    main()
