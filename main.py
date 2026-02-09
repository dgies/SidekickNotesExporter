import argparse
import string
import os

# remove invalid chars, trim length
def create_valid_filename(filename: str) -> str:
    valid_chars = "-_.() %s%s" % (string.ascii_letters, string.digits)
    validated = ''.join(c for c in filename if c in valid_chars)
    return validated[:128]

# Search RTF doc for subject and sanitize
def find_subject(rtf: str):
    lines = rtf.split('\n')
    line_num = 1
    while line_num < len(lines):
        line = lines[line_num]
        if line.startswith('{\\colortbl'): # reject formatting lines
            line_num += 1
            continue
        subject = ' '.join(line.split(' ')[1:]) # grab stuff after intro RTF
        # clean out common RTF
        subject = subject. \
            replace('\\strike0', '-').\
            replace('\\strike', '-').\
            replace('\\f0', '').\
            replace('\\f1', ''). \
            replace('\\b0', ''). \
            replace('\\b', ''). \
            replace('\\tab', '').\
            replace('\\', '-'). \
            replace('/', '-')
        subject = subject.strip('.- ')
        subject = create_valid_filename(subject)
        if len(subject) > 0:
            # print(f"{line} -> {subject}")
            # print(f"{subject} <- {line}")
            return subject
        line_num += 1
    return None

class SKNotesExporter:
    def __init__(self):
        parser = argparse.ArgumentParser(description='Process Sidekick Notes file')
        parser.add_argument('--content', help='Path to sknotes.SKContent file')
        parser.add_argument('--output', help='Path to output directory')
        self.args = parser.parse_args()
        if not self.args.content or not self.args.output:
            parser.print_help()
            exit(1)

    def run(self):
        if not os.path.isdir(self.args.output):
            os.mkdir(self.args.output)
        f = open(self.args.content, 'r')
        notes = 0
        # Open the file, split on NULL, for each chunk, save as RTF
        for rtf in f.read().split('\0'):
            if len(rtf) > 0:
                notes += 1
                subject = find_subject(rtf)
                if subject is not None:
                    filename = f"Note {notes} - {subject}.rtf"
                else:
                    filename = f"Note {notes}.rtf"
                print(filename)
                with open(f'{self.args.output}/{filename}', 'w', encoding='utf-8') as f:
                    f.write(rtf)

if __name__ == '__main__':
    me = SKNotesExporter()
    me.run()
