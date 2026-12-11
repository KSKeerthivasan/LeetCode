/**
 * Definition for singly-linked list.
 * public class ListNode {
 *     int val;
 *     ListNode next;
 *     ListNode() {}
 *     ListNode(int val) { this.val = val; }
 *     ListNode(int val, ListNode next) { this.val = val; this.next = next; }
 * }
 */
class Solution {
    public ListNode addTwoNumbers(ListNode l1, ListNode l2) {
        ListNode result = new ListNode();
        ListNode curr=result;
        int sum=0;
        while(l1!=null || l2!=null){
            sum = 0 + sum/10;
            if(l1!=null){
                sum+= l1.val;
                l1=l1.next;
            }
            if(l2!=null){
                sum+= l2.val;
                l2=l2.next;
            }
            curr.next = new ListNode(sum%10);
            curr=curr.next;
        }
        if(sum/10==1){
            curr.next=new ListNode(sum/10);
        }
        return result.next;

    }
}
