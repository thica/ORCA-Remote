# -*- coding: utf-8 -*-

# SPDX-FileCopyrightText: 2013-present Carsten Thielepape <https://www.orca-remote.org>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing                 import Dict
from typing                 import List
from typing                 import Union
from xml.etree.ElementTree  import Element
from xml.etree.ElementTree  import fromstring
from xml.etree.ElementTree  import ParseError
from ORCA.utils.LogError    import LogError
from ORCA.utils.typeconvert.ToUnicode import ToUnicode


def XMLToDic(vElement:Union[Element,str,bytes]) -> Dict:
    """
    converts a xml structure into a dic

    :param vElement: An Elementree Node to convert, or a string / bytes representing a xml structure
    :return: The converted Dictionary
    """

    oElement:Element

    try:
        if isinstance(vElement,str):
            oElement = fromstring(vElement)
        elif isinstance(vElement,bytes):
            try:
                # uses the encoding given in the xml declaration
                oElement = fromstring(vElement)
            except ParseError:
                # missing or wrong encoding
                oElement = fromstring(ToUnicode(vElement))
        else:
            oElement = vElement

        return cXMLToDic(oElement).GetDict()
    except Exception as e:
        LogError(uMsg='XMLToDic: XML Convert error',oException=e)
        LogError(uMsg=str(vElement))
        return {}


class cXMLToDic(dict):
    """
    Converts a Elementree xml node into a dictionary
    """

    def __init__(self, oParentElement: Element):
        super().__init__()
        self.oElement:Element = oParentElement
        # own attributes first, so that the attribute name without index refers to the element itself
        self.AddAttributes(self.oElement,self)
        oChild:Element
        dInnerChild:cXMLToDic
        for oChild in list(oParentElement):
            if len(oChild) == 0:
                # read the text into a local var, the element itself must not be changed
                uText:str = ''
                if oChild.text is not None:
                    uText = oChild.text.strip()
                self._AddToDict(uKey=oChild.tag, vValue=uText)
                self.AddAttributes(oChild,self)
            else:
                dInnerChild = cXMLToDic(oParentElement=oChild)
                self._AddToDict(uKey=dInnerChild.oElement.tag, vValue=dInnerChild)

    def GetDict(self)->Dict:
        """
        Return the attributes as a dict
        """
        return {self.oElement.tag: self}

    # noinspection PyMethodMayBeStatic
    def AddAttributes(self,oNode: Element,dDict:Dict):
        """
        Adds the xml attributes into the Dict tree
        Each attribute is stored with an index (name[0], name[1], ...) for each occurrence
        The attribute name without index always holds the first occurrence
        Attributes with an empty value are skipped
        :param oNode: The xml node to parse the attributes
        :param dDict: The target dict to store the attributes
        """

        uAttribute:str
        uValue:str
        dAttributes:Dict[str,str]
        iIndex:int

        for uAttribute in oNode.attrib:
            uValue = oNode.get(uAttribute, default='')
            if uValue:
                if 'attributes' not in dDict:
                    dDict['attributes'] = {}
                dAttributes = dDict['attributes']
                if uAttribute not in dAttributes:
                    dAttributes[uAttribute] = uValue
                iIndex = 0
                while f'{uAttribute}[{iIndex}]' in dAttributes:
                    iIndex += 1
                dAttributes[f'{uAttribute}[{iIndex}]'] = uValue

    def _AddToDict(self, uKey:str, vValue:Union[str,Dict]) -> None:
        """
        Adds a child node value to the dict. If the tag already exists, the values are collected in a list
        :param uKey: The tag of the child node
        :param vValue: The text of the child node, or the dict of a child node with children
        """

        aValues:List

        if uKey not in self:
            self[uKey] = vValue
        else:
            if isinstance(self[uKey], list):
                aValues = self[uKey]
            else:
                aValues = [self[uKey]]
            self[uKey] = aValues + [vValue]
