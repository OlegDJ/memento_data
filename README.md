# ☠️ Memento Data 🖼️
> _Remember your privacy._

![Karambit Freestylo](resources/karambit_freestylo.gif)

## 👁️ Overview
Memento Data is an open-source cross-platform tool that helps to check up and erase metadata using specific metadata tags in images and videos. Its initial idea is to remove only location-related metadata tags, which is preserved in default settings, though any other metadata tag can also be targeted via config file.

## ✨ Features
| Feature | Description |
| - | - |
| **Check Metadata** | Look through multiple files for any metadata tags with convenient highlighting of targeted tags. |
| **Erase Metadata** | Delete targeted metadata tags from multiple files and leave other tags (which are usually crucial for your devices to interpret the files) untouched. |
| **Popular Media Files Support** | Supports `.png`, `.jpg`, `.jpeg`, `.tiff`, `.webp` images and `.mp4` videos out of the box. Note that even though it is technically possible to add other media extensions to the config and make it work, this is highly experimental and not recommended. |
| **Customizable Config** | Configurable target metadata tags via a simple JSON config file. |
| **Verbose** | Custom logging with threading ensures precise timestamps of detailed messages. |
| **File Preview** | Not sure what you are looking at? Simply select the file in question and see its preview in the bottom left corner. |
| **Multi-Platform** *(De Jure)* | Memento Data can be run on Linux, Windows and Mac, although Linux and Mac builds are not released yet. |
| **Cool 🔥** | How can one say "no" to a good old Windows XP sharp edges of the UI and an edgy karambit knife as the program's logo?! |

## 🛠️ Usage
![Usage Demonstration](resources/usage_demonstration.gif)
1. Launch `Memento Data.exe`.
2. Click **Select Files** to choose image and/or video files. You can always add more files with the same button without overriding previous selection or use **Deselect Files** to clear selected.
3. Then, click **Check Files for Metadata** for the application to look through selected files and highlight targeted tags with `(!)`. If program won't be able to read files' metadata, it will say so and highlight the message with `(x)`.
4. Confirm that the program was able to locate and point out desired tags. You can find a summary of located targeted tags at the end of the log.
	- If for some reason targeted tags are wrong, press **Reset config.** at the bottom of the window. This will reset the config file and you'll be able to add desired tags to it via **Open config file.**.
5. Finally, click **Erase Metadata from Files** once you are certain. After the process is finished, do follow advice in the log and recheck files for metadata. You can also use "**Clear Log**" button.
- Optionally, notice **Open read-me file.** and **Visit GitHub repository.** at the right bottom of the window.
> You can change size of the two panels by moving the "wall" in-between them!

## 📦 Installation
### Setup Application on Windows
1. Find and go to "**Releases**" section on the main page of the repository.
2. Choose desired application version with correct operating system and download it. It is recommended to use the latest release that is also visible from the main page itself.
3. The application comes in a compressed archive. Unpack it wherever you find suitable.
4. All done! You can simply open the directory and start using the program.
> Personally, I was always fond of downloading such software on Windows "the right way". What I mean is moving the application directory to `C:/Users/[YourUserFolder]/AppData/Local/`, and then creating a link to the executable file on desktop by holding Alt key and dragging said file onto the desktop. For power users, I can also suggest creating a link in the Windows' Start Menu.

> As mentioned earlier, Linux and Mac builds are not available yet. You are always welcome to build the source code on your own and suggest the build!

### Setup Source Code
1. Make sure **Python 3.10+** is installed.
2. Download project's repository to desired location.
3. Open its directory in code editor/IDE of choice.
4. I highly recommend to create a separate virtual environment.
5. With created virtual environment and Python interpreter using it, open terminal and write `pip install pillow tkextrafont`.
6. Try to run the `program.py` script. If everything was done correctly, you'll see the app's window appear on your screen.

## 📃 License
Distributed under **MIT License**. See [LICENSE](LICENSE) for more information. Overall, one is allowed to use, copy, modify, distribute, etc. the application and its source code in any way.