import json
import os
import sys
import re

import markdown
import logging

import group
from datetime import datetime

import pathlib
from pathlib import Path
from argparse import ArgumentParser

sys.path.insert(1, '../hal_py/')
import person
from person import Person

# config
CONFIG_FOLDER = "config"
STRINGS_FILE_NAME = "strings.json"
PEOPLE_FILE_NAME  = "people.json"
GROUPS_FILE_NAME  = "groups.json"
MIME_TYPES_FILE_NAME = "mime_types.json"
RESOURCES_FOLDER = "../../github/message_md/resources"

IGNORE_SLUG = "ignore"


def _compatible_person_field(json_person, canonical_key, legacy_key):
    if canonical_key in json_person:
        return json_person[canonical_key]
    return json_person[legacy_key]

# not used yet, thinking about it
class Setting:
    def __init__(self):
        self.key = ""
        self.value = 0

class String:
    def __init__(self):
        self.number = 0
        self.language = 0
        self.text = ""

def Config():
    if _Config._instance is None:
        _Config._instance = _Config()
    return _Config._instance

# keeps all of the configuration
class _Config:
    _instance = None

    def __init__(self, fileName=""):

        self.SETTING_MY_SLUG = "my-slug"
        self.SETTING_OUTPUT_FOLDER = "output-folder"
        self.SETTING_PEOPLE_SUBFOLDER = "people-subfolder"
        self.SETTING_GROUPS_SUBFOLDER = "groups-subfolder"
        self.SETTING_MESSAGES_FILE = "messages-file"
        self.SETTING_ATTACHMENTS_SUBFOLDER = "attachments-subfolder"
        self.SETTING_INCLUDE_TIMESTAMP = "include-timestamp"
        self.SETTING_INCLUDE_QUOTE = "include-quote"
        self.SETTING_COLON_AFTER_CONTEXT = "colon-after-context" 
        self.SETTING_TIME_NAME_SEPARATE = "time-name-separate"
        self.SETTING_MEDIA_SUBFOLDER = "media-subfolder"
        self.SETTING_IMAGE_EMBED = "image-embed"
        self.SETTING_IMAGE_WIDTH = "image-width"
        self.SETTING_ARCHIVE_SUBFOLDER = "archive-subfolder"
        self.SETTING_INCLUDE_REACTIONS = "include-reactions"
        self.SETTING_FOLDER_PER_PERSON = "folder-per-person"
        self.SETTING_FILE_PER_PERSON = "file-per-person"
        self.SETTING_FILE_PER_DAY = "file-per-day"
        self.SETTING_DAILY_NOTES_SUBFOLDER = "daily-notes-subfolder"
        self.SETTING_IMAP_SERVER = "imap-server"
        self.SETTING_EMAIL_FOLDERS = "email-folders"
        self.SETTING_NOT_EMAIL_FOLDERS = "not-email-folders"
        self.SETTING_EMAIL_ACCOUNT = "email-account"
        self.SETTING_MAX_MESSAGES = "max-messages"
        self.SETTING_CREATE_PEOPLE = "create-people"

        # within array of string fields (after loaded)
        self.STRINGS_LANGUAGE_INDEX = 0
        self.STRINGS_NUMBER_INDEX = 1
        self.STRINGS_TEXT_INDEX = 2

        # string fields
        self.LANGUAGE_FIELD = "language"
        self.STRING_NUMBER = "number"
        self.STRING_TEXT = "text"

        # languages
        self.ENGLISH = 1

        # string numbers
        self.STR_NOT_FOUND = 0
        self.STR_AT = 1
        self.STR_ERROR = 2
        self.STR_COULD_NOT_OPEN_FILE = 3
        self.STR_PERSON_NOT_FOUND = 4
        self.STR_FAILED_TO_WRITE = 6
        self.STR_COULD_NOT_LOAD_MIME_TYPES = 7
        self.STR_UNKNOWN_MIME_TYPE = 8
        self.STR_COULD_NOT_MOVE_THE_ATTACHMENT = 9
        self.STR_COULD_NOT_MOVE_MESSAGES_FILE = 10
        self.STR_COULD_NOT_OPEN_MESSAGES_FILE = 11
        self.STR_COULD_CREATE_ARCHIVE_SUBFOLDER = 12
        self.STR_MOBILE_NOT_FOUND = 13
        self.STR_NO_MESSAGE_BODY_OR_ATTACHMENT = 15
        self.STR_SOURCE_MESSAGE_FILE = 16
        self.STR_DONT_PRINT_DEBUG_MSGS = 17
        self.STR_OUTPUT_FOLDER = 18
        self.STR_SOURCE_FOLDER = 19
        self.STR_COULD_NOT_LOAD_CONFIG = 20
        self.STR_LANGUAGE_SETTING = 21
        self.STR_MY_SLUG_SETTING = 22
        self.STR_COULD_NOT_COPY_MESSAGES_FILE = 23
        self.STR_COULD_NOT_FIND_A_GROUP = 24
        self.STR_FROM_DATE = 25
        self.STR_CONFIG_FOLDER = 26
        self.STR_EMAIL_ACCOUNT = 27
        self.STR_PASSWORD = 28
        self.STR_IMAP_SERVER = 29
        self.STR_EMAIL_FOLDERS = 30
        self.STR_MAX_MESSAGES = 31
        self.STR_NO_FIRST_NAME = 32
        self.STR_NO_CONVERSATION_ID = 33
        self.STR_FULL_NAME_NOT_FOUND = 34
        self.STR_CREATE_PEOPLE = 35
        self.STR_NO_FIRST_NAME_FOR_SLUG = 36
        self.STR_FAILED_TO_PARSE_ATTACHMENT = 37
        self.STR_FAILED_TO_PARSE_ATTACHMENT_HEIGHT = 38
        self.STR_FAILED_TO_PARSE_ATTACHMENT_WIDTH = 39
        self.STR_FAILED_TO_PARSE_ATTACHMENT_SIZE = 40
        self.STR_COULD_NOT_PROCESS_MMS_PART = 41
        self.STR_NO_PERSON_WITH_PHONE_NUMBER = 42
        self.STR_COULD_NOT_FIND_MESSAGES_FILE = 43
        self.STR_NO_PERSON_WITH_EMAIL = 44
        self.STR_COULD_NOT_CREATE_MEDIA_FOLDER = 45
        self.STR_DATE_STRING_DOES_NOT_MATCH_FORMAT = 46
        self.STR_THESE_EMAIL_ADDRESSES_NOT_FOUND = 47
        self.STR_OR_WITH_FULL_NAME = 48
        self.STR_COULD_NOT_SETUP = 49
        self.STR_COULD_NOT_CREATE_ATTACHMENTS_SUBFOLDER = 50

        self.MAX_LEN_QUOTED_TEXT = 70

        # fields in people file (PEOPLE_FILE_NAME)
        self.PERSON_FIELD_SLUG = "slug"
        self.PERSON_FIELD_FIRST_NAME = "first_name"
        self.PERSON_FIELD_LAST_NAME = "last_name"
        self.PERSON_FIELD_IGNORE = "ignore"
        self.PERSON_FIELD_FULL_NAME = "profile_full_name"
        self.PERSON_FIELD_MOBILE = "mobile"
        self.PERSON_FIELD_EMAIL = "email"
        self.PERSON_FIELD_EMAILS = "emails"
        self.PERSON_FIELD_LINKEDIN_ID = "linkedin_id"
        self.PERSON_FIELD_CONVERSATION_ID = "conversation_id"
        self.PERSON_FIELD_SIGNAL_ACI = "signal_aci"

        # fields in groups file (GROUPS_FILE_NAME)
        self.GROUP_COLLECTION = "groups"
        self.GROUP_FIELD_ID = "id"
        self.GROUP_FIELD_SLUG = "slug"
        self.GROUP_FIELD_DESCRIPTION = "description"
        self.GROUP_FIELD_PEOPLE = "people"
        self.GROUP_FIELD_CONVERSATION_ID = "conversation-id"
        self.GROUP_FIELD_SIGNAL_GROUP_KEY = "signal-group-key"

        # within array of person fields (after loaded)
        # #todo this is STUPID and needs to be removed!
        self.PERSON_INDEX_NUMBER = 0
        self.PERSON_INDEX_SLUG = 1
        self.PERSON_INDEX_FIRST_NAME = 2

        self.settings = []
        self.strings = []
        self.people = []
        self.groups = []
        self.mime_types = []

        self.debug = False

        self.me = person.Person()
    
        # set the default config folder to the folder where this
        # script was run plus 
        folder = os.path.dirname(os.path.realpath(__file__))
        self.config_folder = os.path.join(folder, CONFIG_FOLDER)

        self.settings_filename = "settings.json"
        self.service = ""
        self.filename = fileName
        self.language = self.ENGLISH
        self.media_subfolder = "media"
        self.image_embed = True
        self.image_width = 450
        self.source_folder = "../../messages"
        self.output_folder = "../../output"
        self.attachments_subfolder = "attachments"
        self.archive_subfolder = "archive"
        self.people_subfolder = "People"
        self.groups_subfolder = "groups"
        self.daily_notes_subfolder = "Daily Notes"
        self.include_timestamp = True
        self.include_quote = True
        self.colon_after_context = False
        self.include_reactions = False
        self.time_name_separate = False
        self.folder_per_erson = True
        self.file_per_person = True
        self.file_per_day = True
        self.from_date = '1900-01-01'  # Default to beginning of time instead of today
        self.imap_server = ""
        self.email_account = ""
        self.email_folders = ""
        self.not_email_folders = ""
        self.password = ""
        self.max_messages = 10000
        self.phone_not_found = [] # array of phone numbers not found
        self.slugs_not_found = [] # array of slugs not found
        self.ids_not_found = [] # array of conversation IDs not found
        self.names_not_found = [] # Signal full name
        self.create_people = False

    def __str__(self):
        """
        Return a string represention of the configuration.
        """
        
        output = self.SETTING_MY_SLUG + ": " + str(self.me.slug) + "\n"
        output += "config_folder: " + str(self.config_folder) + "\n"
        output += self.SETTING_ATTACHMENTS_SUBFOLDER + ": " + str(self.attachments_subfolder) + "\n"
        output += self.SETTING_ARCHIVE_SUBFOLDER + ": " + str(self.archive_subfolder) + "\n"
        output += self.SETTING_OUTPUT_FOLDER + ": " + str(self.output_folder) + "\n"
        output += self.SETTING_MEDIA_SUBFOLDER + ": " + str(self.media_subfolder) + "\n"
        output += self.SETTING_IMAGE_EMBED + ": " + str(self.image_embed) + "\n"
        output += self.SETTING_IMAGE_WIDTH + ": " + str(self.image_width) + "\n"
        output += self.SETTING_FOLDER_PER_PERSON + ": " + str(self.folder_per_person) + "\n"
        output += self.SETTING_FILE_PER_PERSON + ": " + str(self.file_per_person) + "\n"
        output += self.SETTING_FILE_PER_DAY + ": " + str(self.file_per_day) + "\n"
        output += self.SETTING_INCLUDE_TIMESTAMP + ": " + str(self.include_timestamp) + "\n"
        output += self.SETTING_INCLUDE_REACTIONS + ": " + str(self.include_reactions) + "\n"
        output += self.SETTING_INCLUDE_QUOTE + ": " + str(self.include_quote) + "\n"
        output += self.SETTING_COLON_AFTER_CONTEXT + ": " + str(self.colon_after_context) + "\n"
        output += self.SETTING_TIME_NAME_SEPARATE + ": " + str(self.time_name_separate) + "\n"
        output += self.SETTING_DAILY_NOTES_SUBFOLDER + ": " + str(self.daily_notes_subfolder) + "\n"
        output += self.SETTING_IMAP_SERVER + ": " + str(self.imap_server) + "\n"
        output += self.SETTING_EMAIL_ACCOUNT + ": " + str(self.email_account) + "\n"
        output += self.SETTING_EMAIL_FOLDERS + ": " + str(self.email_folders) + "\n"
        output += self.SETTING_NOT_EMAIL_FOLDERS + ": " + str(self.not_email_folders) + "\n"
        output += self.SETTING_MAX_MESSAGES + ": " + str(self.max_messages) + "\n"
        output += self.SETTING_CREATE_PEOPLE + ": " + str(self.create_people) + "\n"
        
        return output

    def load_settings(self):
        """
        Load the settings from the `self.settings_filename` file in the 
        config folder.
        
        Returns:
            bool: True if settings were loaded successfully, False otherwise.
        """

        result = False
        settings_file = False

        try:
            settings_filename = os.path.join(self.config_folder, self.settings_filename)
            logging.info("settings_filename='{settings_filename}'")

            try:
                settings_file = open(settings_filename, 'r')
            except FileNotFoundError:
                logging.info(f"Settings file {settings_filename} not found, using default settings")
                # Create default settings or handle gracefully
                return
            except Exception as e:
                logging.error(f"Error opening settings file {settings_filename}: {e}")
                return
            if settings_file:

                self.settings = json.load(settings_file)
                self.archive_subfolder = os.path.join(self.source_folder, self.settings[self.SETTING_ARCHIVE_SUBFOLDER])
                messages_filename = self.settings[self.SETTING_MESSAGES_FILE]
                
                if messages_filename:
                    self.filename = os.path.join(self.source_folder, messages_filename)

                    try:
                        self.attachments_subfolder = self.settings[self.SETTING_ATTACHMENTS_SUBFOLDER]
                        self.output_folder = self.settings[self.SETTING_OUTPUT_FOLDER]
                        self.groups_subfolder = self.settings[self.SETTING_GROUPS_SUBFOLDER]
                        self.media_subfolder = self.settings[self.SETTING_MEDIA_SUBFOLDER]
                        self.daily_notes_subfolder = self.settings[self.SETTING_DAILY_NOTES_SUBFOLDER]
                        self.image_embed = self.settings[self.SETTING_IMAGE_EMBED]
                        self.image_width = self.settings[self.SETTING_IMAGE_WIDTH]
                        self.include_timestamp = bool(self.settings[self.SETTING_INCLUDE_TIMESTAMP])
                        self.include_quote = bool(self.settings[self.SETTING_INCLUDE_QUOTE])
                        self.colon_after_context = bool(self.settings[self.SETTING_COLON_AFTER_CONTEXT])
                        self.time_name_separate = bool(self.settings[self.SETTING_TIME_NAME_SEPARATE])
                        self.include_reactions = bool(self.settings[self.SETTING_INCLUDE_REACTIONS])
                        self.folder_per_person = bool(self.settings[self.SETTING_FOLDER_PER_PERSON])
                        self.file_per_person = bool(self.settings[self.SETTING_FILE_PER_PERSON])
                        self.file_per_day = bool(self.settings[self.SETTING_FILE_PER_DAY])
                        self.create_people = bool(self.settings[self.SETTING_CREATE_PEOPLE])
                    except:
                        pass

                # this can be passed on the command line
                try:
                    self.me.slug = self.settings[self.SETTING_MY_SLUG]
                except:
                    pass

                # these can be passed on the command line
                try:
                    self.imap_server = self.settings[self.SETTING_IMAP_SERVER]
                    self.max_messages = self.settings[self.SETTING_MAX_MESSAGES]
                    self.email_account = self.settings[self.SETTING_EMAIL_ACCOUNT]
                    self.email_folders = self.settings[self.SETTING_EMAIL_FOLDERS].split(';')
                    if self.email_folders == ['']:
                        self.email_folders = []
                    self.not_email_folders = self.settings[self.SETTING_NOT_EMAIL_FOLDERS].split(';')
                    if self.not_email_folders == ['']:
                        self.not_email_folders = []
                except:
                    pass
           
                result = True

                settings_file.close()

        except Exception as e:
            logging.error(f"Error loading settings: {e}") 
            pass

        return result
    
    def set_me(self, the_person):
        me = self.me
        me.slug = the_person.slug
        me.first_name = the_person.first_name
        me.last_name = the_person.last_name
        me.identity.full_name = the_person.identity.full_name
        me.contact.mobile = the_person.contact.mobile
        me.mobile = the_person.contact.mobile
        me.linkedin_id = the_person.socials.linkedin_id
        me.email_addresses = the_person.email_addresses
        me.conversation_id = the_person.conversation_id
        me.folder_created = the_person.folder_created
        me.messages = []

    def get_arguments(self):
        """
        Parse the command line arguments and return them as an object.
        """

        parser = ArgumentParser()

        parser.add_argument("-c", "--config", dest="config_folder", default=".",
                            help=self.get_str(self.STR_CONFIG_FOLDER))
        
        parser.add_argument("-s", "--source_folder", dest="source_folder", default=".",
                            help=self.get_str(self.STR_SOURCE_FOLDER))
        
        parser.add_argument("-f", "--file", dest="filename",
                            help=self.get_str(self.STR_SOURCE_MESSAGE_FILE), metavar="FILE")
        
        parser.add_argument("-o", "--output_folder", dest="output_folder", default=".",
                            help=self.get_str(self.STR_OUTPUT_FOLDER))
        
        parser.add_argument("-l", "--language", dest="language", default="1",
                            help=self.get_str(self.STR_LANGUAGE_SETTING))
        
        parser.add_argument("-m", "--my_slug", dest="my_slug", default="",
                            help=self.get_str(self.STR_MY_SLUG_SETTING))
        
        parser.add_argument("-d", "--debug",
                            action="store_true", dest="debug", default=False,
                            help=self.get_str(self.STR_DONT_PRINT_DEBUG_MSGS))
        
        parser.add_argument("-b", "--begin", dest="from_date", default="",
                            help=self.get_str(self.STR_FROM_DATE))
        
        parser.add_argument("-i", "--imap", dest="imap_server", default="",
                            help=self.get_str(self.STR_IMAP_SERVER))
        
        parser.add_argument("-e", "--email", dest="email_account", default="",
                            help=self.get_str(self.STR_EMAIL_ACCOUNT))

        parser.add_argument("-p", "--password", dest="password", default="",
                            help=self.get_str(self.STR_PASSWORD))
        
        parser.add_argument("-r", "--folders", dest="password", default="",
                            help=self.get_str(self.STR_EMAIL_FOLDERS))
        
        parser.add_argument("-x", "--max", dest="max_messages", default="",
                            help=self.get_str(self.STR_MAX_MESSAGES))
        
        parser.add_argument("-a", "--add", action="store_true", dest="create_people", default="",
                            help=self.get_str(self.STR_CREATE_PEOPLE))
        
        args = parser.parse_args()

        return args

    def setup(self, service, messages_file_needed=True):
        """
        Load the configuration settings and override where command-line options
        were provided.

        Parameters:
        service (str): The service to set up, e.g. "signal"
        messages_file_needed (bool): Whether a messages file is needed 
        """

        loaded = False
        init = False

        if len(service):
            self.service = service

        # load the command-line arguments
        args = self.get_arguments()

        if not args: 
            return init

        # need this since `load_settings` needs to know where to 
        # find the config
        if args.config_folder:
            self.config_folder = args.config_folder

        self.load_settings()

        # Keep the raw archive setting so it can be safely recomputed if
        # command-line options override the source folder.
        archive_setting = None
        try:
            archive_setting = self.settings[self.SETTING_ARCHIVE_SUBFOLDER]
        except Exception:
            pass

        if args.debug:
            self.debug = args.debug

        # then override them with any command line settings
        if args.source_folder:
            self.source_folder = args.source_folder

        if args.filename:
            self.filename = os.path.join(args.source_folder, args.filename)
        
        if args.output_folder:
            self.output_folder = args.output_folder
        
        if args.my_slug:
            self.me.slug = args.my_slug

        if args.from_date:
            self.from_date = args.from_date

        if args.imap_server:
            self.imap_server = args.imap_server

        if args.email_account:
            self.email_account = args.email_account

        if args.password:
            self.password = args.password

        if args.max_messages:
            self.max_messages = int(args.max_messages)

        if args.create_people:
            self.create_people = args.create_people

        # Recompute archive folder using the final source folder.
        # load_settings() computes this before command-line overrides, which can
        # otherwise leave stale paths like ../../messages/archive.
        if archive_setting:
            if os.path.isabs(archive_setting):
                self.archive_subfolder = archive_setting
            else:
                self.archive_subfolder = os.path.join(self.source_folder, archive_setting)
        elif not os.path.isabs(self.archive_subfolder):
            self.archive_subfolder = os.path.join(self.source_folder, self.archive_subfolder)

        if self.load_strings():
            if self.load_mime_types():
                if self.load_people():
                    if self.load_groups():
                        loaded = True
                    else:
                        print(self.get_str(self.STR_COULD_NOT_LOAD_CONFIG) + ": " + GROUPS_FILE_NAME)   

        self.people_folder = os.path.join(self.output_folder, self.people_subfolder)
        self.groups_folder = os.path.join(self.people_folder, self.groups_subfolder)

        if self.debug == True:
            print(self)

        if loaded and self.me.slug:
            # email service doesn't require a messages file
            if self.service == markdown.YAML_SERVICE_EMAIL:
                if not self.email_account:
                    print('Need an email address. Use "-e <email_address>"')
                elif not self.password:
                    print('Need an email password. Use "-p <password>"')
                elif not self.imap_server:
                    print('Need an IMAP server. Use "-i <server>"')
                else:
                    init = True
            elif not self.filename:
                print('No messages file specified')
            elif not os.path.exists(self.filename) and messages_file_needed:
                print('The messages file "' + self.filename + '" could not be found')
            else:
                init = True
        
        elif not self.me.slug:
            print('Your slug is not defined. Use \"-m slug\" to specify it.')
            print('Setup failed.')
        
        return init

    def load_strings(self):
        """
        Load the strings from the `strings.json` file and return the number of
        strings loaded.
        """

        try:
            strings_filename = os.path.join(RESOURCES_FOLDER, STRINGS_FILE_NAME)
            strings_file = open(strings_filename, 'r')

            if strings_file:
                for line in strings_file:
                    line = line.rstrip()
                    try:
                        x = json.loads(line)
                        string = [x[self.LANGUAGE_FIELD], x[self.STRING_NUMBER], x[self.STRING_TEXT]]
                        self.strings.append(string)
                    except Exception as e:
                        pass
                strings_file.close()
            else:
                print('failed to open ' + strings_filename)
        except Exception as e:
            print(e)
        
        return len(self.strings)
    
    def get_mime_type(self, filename):
        """
        Given a filename, return the MIME type or None if none found.

        Parameters:
        filename (str): The name of the file to check for MIME type.   
        """
        try:
            # ensure the MIME types are loaded
            if not self.mime_types:
                raise ValueError("MIME types are not loaded.")
            
            # extract the file extension (case-insensitive)
            suffix = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
            
            # directly find the MIME type in the reverse mapping
            for mime_type, ext in self.mime_types.items():
                if ext.lower() == suffix:
                    return mime_type

        except ValueError as e:
            print(f"Error: {e}")
        except Exception as e:
            print(f"Unexpected error determining MIME type: {e}")

        # default to None if no match is found
        return None
        
    def load_mime_types(self):
        """
        Load the MIME types from a JSON file and return the mapping.
        e.g. `jpg` is JPEG
        """

        self.mime_types = None
        
        try:
            # build the path to the MIME types file
            mime_types_filename = os.path.join(RESOURCES_FOLDER, MIME_TYPES_FILE_NAME)
            
            # use a context manager to handle the file
            with open(mime_types_filename, 'r') as mime_types_file:
                self.mime_types = json.load(mime_types_file)
        
        except FileNotFoundError:
            print(f"Error: MIME types file not found at {mime_types_filename}")
        
        except json.JSONDecodeError as e:
            print(f"Error: Failed to parse MIME types file: {e}")

        except Exception as e:
            print(f"Error: An unexpected error occurred: {e}")

        if self.mime_types is None:
            print(self.get_str(self.STR_COULD_NOT_LOAD_MIME_TYPES))
        
        return self.mime_types
    
    def get_first_name_by_number(self, number):
        """
        Lookup a person's first name from their mobile number.

        Parameters:
        number (str): The phone number to look up, can be in various formats.   
        
        Returns:
        str: The first name of the person if found, otherwise an empty string.
        
        Notes:
        Lookup a person's first name from their mobile number. Matches
        the last 10 digits which is not perfect but good enough for me! 

        Why do this? because sometimes numbers are shown with "+1" for 
        their country code and other times not. For example:

        '2985551212' and '+12895551212'
        """
        
        global Strings

        first_name = ""
        the_person = self.get_person_by_number(number, self.people)
        
        if the_person:
            try: 
                first_name = the_person.first_name
            except Exception as e:   
                print(self.get_str(self.STR_NO_FIRST_NAME) + ": " + number)
                print(e)
                pass

        if not first_name and self.debug and len(number) not in self.phone_not_found:
            print(self.get_str(self.STR_PERSON_NOT_FOUND) + ": " + number)
            self.phone_not_found.append(number)

        return first_name

    def get_first_name_by_slug(self, slug):
        """
        Lookup a person's first_name from their slug.
        """

        first_name = ""

        for the_person in self.people:
            if the_person.slug == slug:
                first_name = the_person.first_name

        if not first_name and self.debug and slug not in self.slugs_not_found:
            print(self.get_str(self.STR_PERSON_NOT_FOUND) + " " + slug)
            self.slugs_not_found.append(slug)

        return first_name
    
    def get_group_slug_by_phone_numbers(self, phone_numbers):
        """
        Lookup the group slug based on a collection of phone numbers.
        """
        slugs = []
        slug = ""
        found = False

        # first get the slugs for the phone numbers
        for phone_number in phone_numbers:
            the_person = self.get_person_by_number(phone_number)
            if the_person:
                slugs.append(the_person.slug)
        
        # add myself to the slugs if not there already
        if self.me.slug not in slugs:
            slugs.append(self.me.slug)

        if len(slugs):
            for the_group in self.groups:
                # use set() in case they're not in the same order
                if set(the_group.members) == set(slugs):
                    slug = the_group.slug
                    found = True
                    break

        if not found:
            print(self.get_str(self.STR_COULD_NOT_FIND_A_GROUP) + str(slugs))

        return slug
                    
    def get_group_slug(self, id):
        """
        Lookup the group slug based on a group ID.
        """
        slug = ""

        for the_group in self.groups:
            if the_group.id == id:
                slug = the_group.slug
        
        return slug

    def get_group_slug_by_conversation_id(self, id):
        """
        Lookup the group slug based on a conversation ID.
        """ 
        slug = ""

        for the_group in self.groups:
            if the_group.conversation_id == id:
                slug = the_group.slug
        
        return slug

    def get_group_slug_by_signal_group_key(self, key):
        """
        Lookup the group slug based on a Signal group-key fingerprint.
        """
        if not key:
            return ""

        for the_group in self.groups:
            if the_group.signal_group_key == key:
                return the_group.slug

        return ""
    
    def parse_email(the_person, data):
        """
        Parse the email address(es) for the person. Placeholder for now
        """
        count = 0

        return count

    def load_people(self):
        """
        Load the people and return the number of people loaded from the 
        `people.json` config file.
        """

        try:
            people_filename = os.path.join(self.config_folder, PEOPLE_FILE_NAME)
            people_file = open(people_filename, 'r', encoding="utf-8")

            print(people_filename)
            if not os.path.exists(people_filename):
                return False

            try:
                json_people = json.load(people_file)
            except Exception as e:
                print(e)
                return False    

            for json_person in json_people:
                try:
                    the_person = person.Person()

                    # the person must have a slug
                    the_person.slug = json_person[self.PERSON_FIELD_SLUG]

                    if the_person.slug == IGNORE_SLUG:
                        the_person.ignore = True

                    # the person can optionally have these fields
                    try:
                        the_person.first_name = _compatible_person_field(
                            json_person,
                            self.PERSON_FIELD_FIRST_NAME,
                            "first-name",
                        ) or ""
                    except:
                        pass
                    
                    try:
                        the_person.last_name = _compatible_person_field(
                            json_person,
                            self.PERSON_FIELD_LAST_NAME,
                            "last-name",
                        ) or ""
                    except:
                        pass

                    try:                            
                        the_person.identity.full_name = _compatible_person_field(
                            json_person,
                            self.PERSON_FIELD_FULL_NAME,
                            "profile-full-name",
                        ) or ""
                    except:
                        pass

                    the_identity = the_person.identity
                    if not the_identity.full_name:
                        if the_identity.first_name and the_identity.last_name:
                            the_person.identity.full_name = the_identity.first_name + " " + the_identity.last_name
                        elif the_identity.first_name:
                            the_person.identity.full_name = the_identity.first_name
                        elif the_identity.last_name:
                            the_person.identity.full_name = the_identity.last_name

                    if not the_person.first_name and the_identity.full_name.strip():
                        the_person.first_name = the_identity.full_name.split()[0]
                        logging.warning(
                            "Person %r has no configured first_name; using %r from "
                            "profile_full_name for message headers.",
                            the_person.slug, the_person.first_name,
                        )

                    try:
                        the_person.socials.linkedin_id = _compatible_person_field(
                            json_person,
                            self.PERSON_FIELD_LINKEDIN_ID,
                            "linkedin-id",
                        )
                    except:
                        pass

                    the_person.socials.signal_aci = json_person.get(
                        self.PERSON_FIELD_SIGNAL_ACI, ""
                    ) or ""

                    mobile = json_person.get(self.PERSON_FIELD_MOBILE)
                    normalized_mobile = self.normalize_mobile(mobile)
                    if normalized_mobile:
                        the_person.contact.mobile = normalized_mobile
                    elif isinstance(mobile, str) and ("@" in mobile or any(ch.isalpha() for ch in mobile)):
                        # Ignore malformed mobile values such as email addresses.
                        # They belong in the email fields, not the phone field.
                        pass
                    
                    try:
                            email_addresses = json_person.get(
                                self.PERSON_FIELD_EMAILS,
                                json_person.get(self.PERSON_FIELD_EMAIL, ""),
                            )
                            if isinstance(email_addresses, str):
                                separator = "," if self.PERSON_FIELD_EMAILS in json_person else ";"
                                email_addresses = email_addresses.split(separator)
                            the_person.email_addresses = [
                                email_address.strip().lower()
                                for email_address in email_addresses
                                if email_address.strip()
                            ]
                    except:
                        pass #not everyone needs one of thesex

                    try:
                        the_person.conversation_id = _compatible_person_field(
                            json_person,
                            self.PERSON_FIELD_CONVERSATION_ID,
                            "conversation-id",
                        )
                    except:
                        pass # not everyone will have one of these

                    # add this person to the collection of people
                    self.people.append(the_person)

                    # see if it's me and save me!
                    # @todo: don't think me should be a separate object in config, just the slug
                    if the_person.slug == self.me.slug:
                        self.set_me(the_person)

                except Exception as e:
                    print('Error loading person: ' + the_person.slug)
                    print(e)
                    pass

        except Exception as e:
            print(e)
            return

        people_file.close()

        return len(self.people)

    def load_groups(self):
        """
        Load the groups from the `groups.json` config file and return the number
        of groups loaded.
        """

        try:
            groups_filename = os.path.join(self.config_folder, GROUPS_FILE_NAME)
            groups_file = open(groups_filename, 'r', encoding="utf-8")
            json_groups = json.load(groups_file)

            for json_group in json_groups[self.GROUP_COLLECTION]:
                the_group = group.Group()
                try:
                    the_group.id = json_group[self.GROUP_FIELD_ID]
                    the_group.slug = json_group[self.GROUP_FIELD_SLUG]
                    the_group.description = json_group[self.GROUP_FIELD_DESCRIPTION]
                    try:
                        the_group.conversation_id = json_group[self.GROUP_FIELD_CONVERSATION_ID]
                    except:
                        pass
                    the_group.signal_group_key = json_group.get(
                        self.GROUP_FIELD_SIGNAL_GROUP_KEY, ""
                    ) or ""
                    try:
                        the_group.members = [person_slug for person_slug in json_group[self.GROUP_FIELD_PEOPLE]]
                        self.groups.append(the_group)
                    except:
                        pass

                except:
                    pass

            groups_file.close()
        
        except Exception as e:
            print(e)

        return len(self.groups)
    
    def normalize_mobile(self, number):
        if not number:
            return ""
        number = str(number).strip()
        if not number:
            return ""
        if "@" in number or re.search(r"[A-Za-z]", number):
            return ""
        digits = re.sub(r"\D", "", number)
        if len(digits) == 11 and digits.startswith("1"):
            digits = digits[1:]
        if len(digits) < 7:
            return ""
        return digits

    def save_people(self):
        try:
            os.makedirs(self.config_folder, exist_ok=True)
            people_file = os.path.join(self.config_folder, PEOPLE_FILE_NAME)
            json_people = []
            for the_person in self.people:
                if the_person.ignore and not the_person.slug:
                    continue
                person_data = {
                    self.PERSON_FIELD_SLUG: the_person.slug,
                    self.PERSON_FIELD_FIRST_NAME: the_person.identity.first_name,
                    self.PERSON_FIELD_LAST_NAME: the_person.identity.last_name,
                    self.PERSON_FIELD_FULL_NAME: the_person.identity.full_name,
                }
                if getattr(the_person, "ignore", False):
                    person_data[self.PERSON_FIELD_IGNORE] = True
                normalized_mobile = self.normalize_mobile(getattr(the_person.contact, "mobile", ""))
                if normalized_mobile:
                    person_data[self.PERSON_FIELD_MOBILE] = normalized_mobile
                if the_person.email_addresses:
                    if len(the_person.email_addresses) == 1:
                        person_data[self.PERSON_FIELD_EMAIL] = the_person.email_addresses[0]
                    else:
                        person_data[self.PERSON_FIELD_EMAILS] = the_person.email_addresses
                if the_person.socials.linkedin_id:
                    person_data[self.PERSON_FIELD_LINKEDIN_ID] = the_person.socials.linkedin_id
                if the_person.socials.signal_aci:
                    person_data[self.PERSON_FIELD_SIGNAL_ACI] = the_person.socials.signal_aci
                if the_person.conversation_id:
                    person_data[self.PERSON_FIELD_CONVERSATION_ID] = the_person.conversation_id
                json_people.append(person_data)
            with open(people_file, 'w', encoding='utf-8') as handle:
                json.dump(json_people, handle, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving people: {e}")
            return False

    def write_person_markdown_template(self, the_person, source="Signal"):
        template_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.realpath(__file__))),
            "hal_md",
            "templates",
            "Person.md",
        )
        if not os.path.exists(template_path):
            return ""

        content = open(template_path, 'r', encoding='utf-8').read()
        content = content.replace("first_name:\nlast_name:", f"first_name: {the_person.identity.first_name or ''}\nlast_name: {the_person.identity.last_name or ''}")
        content = content.replace("slug:", f"slug: {the_person.slug}")
        if the_person.identity.full_name:
            content = content.replace("# Person", f"# {the_person.identity.full_name}")
        if the_person.contact.mobile:
            content = content.replace("mobile: ", f"mobile: {self.normalize_mobile(the_person.contact.mobile)} ")
        if the_person.email_addresses:
            content = content.replace("email: ", f"email: {the_person.email_addresses[0]} ")
        if the_person.socials.linkedin_id:
            content = content.replace("linkedin_id: ", f"linkedin_id: {the_person.socials.linkedin_id} ")
            if "1." in content:
                content = content.replace("1.\n", f"1. [LinkedIn](https://www.linkedin.com/in/{the_person.socials.linkedin_id})\n", 1)
        if "## Notes" in content:
            date_today = datetime.today().strftime("%Y-%m-%d")
            notes_line = f"- {date_today}: added from {source}"
            content = content.replace("## Notes\n-", f"## Notes\n{notes_line}\n-", 1)

        output_folder = os.path.join(self.output_folder, self.people_subfolder)
        os.makedirs(output_folder, exist_ok=True)
        person_file = os.path.join(output_folder, the_person.slug + ".md")
        with open(person_file, 'w', encoding='utf-8') as handle:
            handle.write(content)
        return person_file

    def get_or_create_person(self, full_name="", mobile="", email="", linkedin_id="", conversation_id="", source="Signal", prompt=True):
        clean_name = (full_name or "").strip()
        cleaned_email = (email or "").strip().lower()
        cleaned_mobile = self.normalize_mobile(mobile)
        cleaned_linkedin = (linkedin_id or "").strip()

        if cleaned_email:
            for the_person in self.people:
                if cleaned_email in getattr(the_person, "email_addresses", []):
                    return the_person
        if cleaned_mobile:
            normalized_number = self.normalize_mobile(cleaned_mobile)
            for the_person in self.people:
                if self.normalize_mobile(getattr(the_person.contact, "mobile", ""))[-10:] == normalized_number[-10:]:
                    return the_person
        if cleaned_linkedin:
            for the_person in self.people:
                if getattr(the_person.socials, "linkedin_id", "") == cleaned_linkedin:
                    return the_person
        if clean_name:
            for the_person in self.people:
                if getattr(the_person.identity, "full_name", "") == clean_name:
                    return the_person

        if not self.create_people:
            return False

        action = "a"
        if prompt:
            name_hint = clean_name or cleaned_email or cleaned_mobile or cleaned_linkedin or "unknown person"
            choice = input(f"Person not found: {name_hint}. [i]gnore, [a]dd? ").strip().lower()
            while choice not in ["i", "a", ""]:
                choice = input("Choose [i]gnore or [a]dd: ").strip().lower()
            if choice in ["", "a"]:
                action = "a"
            else:
                action = "i"

        if action == "i":
            return False

        new_person = person.Person()
        if clean_name:
            names = clean_name.split()
            if len(names) >= 2:
                new_person.identity.first_name = names[0]
                new_person.identity.last_name = " ".join(names[1:])
            else:
                new_person.identity.first_name = clean_name
            new_person.identity.full_name = clean_name
        elif cleaned_email:
            new_person.identity.full_name = cleaned_email.split('@', 1)[0]
        elif cleaned_mobile:
            new_person.identity.full_name = cleaned_mobile
        elif cleaned_linkedin:
            new_person.identity.full_name = cleaned_linkedin
        else:
            new_person.identity.full_name = "Unknown Person"

        if not new_person.identity.first_name and new_person.identity.full_name:
            parts = new_person.identity.full_name.split()
            if len(parts) > 1:
                new_person.identity.first_name = parts[0]
                new_person.identity.last_name = " ".join(parts[1:])
            else:
                new_person.identity.first_name = new_person.identity.full_name

        base_slug = new_person.identity.generate_slug(new_person.identity.full_name)
        candidate = base_slug or "unknown-person"
        slug = candidate
        counter = 2
        while any(existing.slug == slug for existing in self.people):
            slug = f"{candidate}-{counter}"
            counter += 1
        new_person.slug = slug

        if cleaned_mobile:
            new_person.contact.mobile = cleaned_mobile
        if cleaned_email:
            new_person.email_addresses = [cleaned_email]
        if cleaned_linkedin:
            new_person.socials.linkedin_id = cleaned_linkedin
        if conversation_id:
            new_person.conversation_id = conversation_id

        self.people.append(new_person)
        self.save_people()
        self.write_person_markdown_template(new_person, source=source)
        return new_person

    def get_person_by_email(self, email_address):
        """
        Lookup a person in the people array from their email address.
        """

        result = False

        for the_person in self.people:
            if len(the_person.email_addresses):
                if email_address in the_person.email_addresses:
                    result = the_person
                    break

        return result

    def get_person_by_number(self, number):
        """
        Lookup a person in the people array from their phone number.
        
        Parameters:
        number (str): The phone number to look up, can be in various formats.
        
        Returns:
        Person: The Person object if found, otherwise False.

        Notes:
        Lookup a person in people array from their phone number. Matches
        the last 10 digits which is not perfect but good enough for me! 

        Why do this? because sometimes numbers are shown with "+1" for 
        their country code and other times not. For example:

        '2985551212' and '+12895551212"
        """

        normalized_number = self.normalize_mobile(number)
        for the_person in self.people:
            if len(the_person.contact.mobile):
                try:
                    if self.normalize_mobile(the_person.contact.mobile)[-10:] == normalized_number[-10:]:
                        return the_person
                except:
                    return False

        return False
            
    def get_person_by_full_name(self, name):
        """
        Lookup a person in the people array from their full name.
        
        Parameters:
        name (str): The full name of the person to look up.

        Returns:
        Person: The Person object if found, otherwise False.
            
        Notes:
        Added this for Signal contacts that use "Private" mode which 
        hides their phone number. In that case, we can refer to their 
        `profileFullName' field
        """
        if name:
            for the_person in self.people:
                if the_person.identity.full_name == name:
                    return the_person

        if name not in self.names_not_found:
            # only tell the user that the person was found if `create_people`
            # setting is False because the person will be created if it's True
            if not self.create_people:
                print(self.get_str(self.STR_FULL_NAME_NOT_FOUND) + ": " + name)
            self.names_not_found.append(name)

        return False
                
    def get_person_by_linkedin_id(self, id):
        """
        Lookup a person in the people array from their LinkedIn ID.

        Parameters:
        id (str): The LinkedIn ID to look up.
        
        Returns:
        Person: The Person object if found, otherwise False.
        """

        if not len(id):
            return False

        for the_person in self.people:
            try:
                if the_person.socials.linkedin_id == id:
                    return the_person
            except Exception as e:
                print("Error looking up person by LinkedIn ID.")
                print(e)
                return False

        return False

    def get_person_by_signal_aci(self, aci):
        """
        Lookup a person in the people array from their Signal ACI.
        """
        if not aci:
            return False

        for the_person in self.people:
            if the_person.socials.signal_aci == aci:
                return the_person

        return False
            
    def get_person_by_conversation_id(self, id):
        """
        Lookup a person in the people array from their conversation ID.
        
        Parameters:
        id (str): The conversation ID to look up.
        
        Returns:
        Person: The Person object if found, otherwise False.

        Notes:
        @todo: if this is specific to Signal, should not be here
        
        """

        if len(id):
            for the_person in self.people:
                try:
                    if the_person.conversation_id == id:
                        return the_person
                except Exception as e:
                    print(e)
                    pass
        
        if (id == "c2f6b486-7f31-4f52-8fa8-01e1056cdb72"):
            pass

        # if here, then the `conversation_id` was not associated to anyone
        if id not in self.ids_not_found:
            if self.debug:
                print(self.get_str(self.STR_NO_CONVERSATION_ID) + ": " + id)
            # remember it so we don't display an error every time
            self.ids_not_found.append(id)

        return False
             
    def get_str(self, string_number):
        """
        Get a string from the strings array based on its number and language.
        
        Parameters:
        string_number (str): The string number to look up.  
        
        Returns:
        str: The string text if found, otherwise an empty string.
        """

        result = ""

        for string in self.strings:
            try:
                if (int(string[self.STRINGS_NUMBER_INDEX]) == int(string_number) and
                    int(string[self.STRINGS_LANGUAGE_INDEX]) == self.language):
                    result = string[self.STRINGS_TEXT_INDEX]
            except:
                pass

        return result
    
    def create_media_folder(self, filename, slug):
        """
        Create a media folder for the given filename and return the path.
        
        Parameters:
        filename (str): The name of the file to create a folder for
        slug (str): The slug of the person or group to create folder for
        
        Returns:
        str: The path to the media folder where the file will be stored.
        """

        # find the place to put it
        folder = os.path.join(self.output_folder, self.people_subfolder)
        if slug:
            folder = os.path.join(folder, slug)
        folder = os.path.join(folder, self.media_subfolder)
        file_path = os.path.join(folder, filename)
        
        # if the folder doesn't exist, create it
        if not os.path.exists(folder):
            # create the folder
            os.makedirs(folder)

        return file_path
