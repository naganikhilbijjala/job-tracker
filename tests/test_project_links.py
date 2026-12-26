"""Project links in the profile must reach the resume, even when the model leaves them out."""
import re
import sys
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pdf  # noqa: E402
from ai import add_project_links  # noqa: E402

PROFILE = """# Jane Doe
## Experience
### Globex | Austin, TX
- Built [globex.com](https://globex.com)

## Projects
### FinScope · [Live app ↗](https://finscope.example.app/) | Next.js, React
- Portfolio analytics
### Ledge-Wise | Prisma
- Books, at https://www.ledge.example.app.
### Chat App | Socket.io
- Real-time chat"""


def resume(heading, bullet="- Did a thing"):
    return f"# Jane Doe\n\n## Projects\n{heading}\n{bullet}"


class ProjectLinks(unittest.TestCase):
    def heading(self, heading, bullet="- Did a thing"):
        return add_project_links(resume(heading, bullet), PROFILE).split("\n")[3]

    def test_adds_missing_link(self):
        want = "### FinScope · [finscope.example.app](https://finscope.example.app/) | React"
        self.assertEqual(self.heading("### FinScope | React"), want)
        self.assertEqual(self.heading("### FinScope · Live app ↗ | React"), want)
        self.assertEqual(self.heading("### FinScope"), want.removesuffix(" | React"))

    def test_link_in_profile_bullet_and_name_spelling(self):
        self.assertEqual(self.heading("### LedgeWise | Prisma"),
                         "### LedgeWise · [ledge.example.app](https://www.ledge.example.app) | Prisma")

    def test_existing_links_stay(self):
        for h in ("### [FinScope](https://finscope.example.app/) | React", "### FinScope · https://other.example | React"):
            self.assertEqual(self.heading(h), h)
        self.assertEqual(self.heading("### FinScope | React", "- See https://finscope.example.app"), "### FinScope | React")

    def test_never_invents_a_link(self):
        for h in ("### Chat App | Socket.io", "### Unknown | Go"):
            self.assertEqual(self.heading(h), h)
        self.assertEqual(add_project_links(resume("### FinScope"), None), resume("### FinScope"))

    def test_only_touches_projects(self):
        text = "# Jane\n## Experience\n### FinScope | Austin, TX\n- Work"
        self.assertEqual(add_project_links(text, PROFILE), text)

    def test_running_twice_changes_nothing(self):
        once = add_project_links(resume("### FinScope | React"), PROFILE)
        self.assertEqual(add_project_links(once, PROFILE), once)

    def test_link_is_clickable_in_the_pdf(self):
        data, _ = pdf.render(add_project_links(resume("### FinScope | React"), PROFILE))
        self.assertIn(b"/URI (https://finscope.example.app/)", data)
        streams = b"".join(zlib.decompress(x) for x in re.findall(rb"stream\n(.*?)\nendstream", data, re.S))
        self.assertIn(b"finscope.example.app", streams)


if __name__ == "__main__":
    unittest.main()
